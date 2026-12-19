import json
from threading import Lock

from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from .models import CriticalIssue, Issue, LowPriorityIssue, Reporter

write_lock = Lock()


def read_records(collection):
    path = settings.DATA_DIR / f"{collection}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def get_records(request, collection):
    records = read_records(collection)
    raw_id = request.GET.get("id")
    if raw_id is not None:
        try:
            record_id = int(raw_id)
        except ValueError:
            return JsonResponse({"error": "ID must be an integer"}, status=400)
        for record in records:
            if record["id"] == record_id:
                return JsonResponse(record)
        name = "Issue" if collection == "issues" else "Reporter"
        return JsonResponse({"error": f"{name} not found"}, status=404)

    status = request.GET.get("status")
    if collection == "issues" and status is not None:
        records = [record for record in records if record["status"] == status]
    return JsonResponse(records, safe=False)


def create_record(request, collection):
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeError):
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    if not isinstance(data, dict):
        return JsonResponse({"error": "Expected a JSON object"}, status=400)

    model = Reporter
    if collection == "issues":
        if data.get("priority") == "critical":
            model = CriticalIssue
        elif data.get("priority") == "low":
            model = LowPriorityIssue
        else:
            model = Issue
    try:
        entity = model(**data)
    except TypeError:
        return JsonResponse({"error": "Missing or unexpected fields"}, status=400)
    try:
        entity.validate()
    except ValueError as error:
        return JsonResponse({"error": str(error)}, status=400)

    result = entity.to_dict()
    with write_lock:
        records = read_records(collection)
        if any(row["id"] == entity.id for row in records):
            return JsonResponse({"error": "Duplicate ID"}, status=400)
        if isinstance(entity, Issue) and not any(
            row["id"] == entity.reporter_id for row in read_records("reporters")
        ):
            return JsonResponse({"error": "Reporter not found"}, status=400)

        records.append(result)
        path = settings.DATA_DIR / f"{collection}.json"
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(records, indent=2), encoding="utf-8")
        temporary.replace(path)

    if isinstance(entity, Issue):
        result["message"] = entity.describe()
    return JsonResponse(result, status=201)


@require_http_methods(["GET", "POST"])
def reporters(request):
    if request.method == "POST":
        return create_record(request, "reporters")
    return get_records(request, "reporters")


@require_http_methods(["GET", "POST"])
def issues(request):
    if request.method == "POST":
        return create_record(request, "issues")
    return get_records(request, "issues")
