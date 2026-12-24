
from fastapi import APIRouter, HTTPException, Query
from app.database import supabase

router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"]
)


def get_summary_data():
    response = (
        supabase
        .table("traffic_summary")
        .select("label,source_file,total_traffic")
        .execute()
    )
    return response.data or []


@router.get("/summary")
def get_dashboard_summary():
    try:
        total_result = (
            supabase
            .table("network_traffic")
            .select("id", count="exact")
            .limit(1)
            .execute()
        )

        data = get_summary_data()

        benign = sum(
            int(item["total_traffic"])
            for item in data
            if item["label"] == "BENIGN"
        )

        attack = sum(
            int(item["total_traffic"])
            for item in data
            if item["label"] != "BENIGN"
        )

        return {
            "status": "success",
            "total_traffic": total_result.count,
            "benign": benign,
            "attack": attack,
            "total_labels": len({
                item["label"] for item in data
            })
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/labels")
def get_label_distribution():
    try:
        data = get_summary_data()
        labels = {}

        for item in data:
            label = item["label"]
            labels[label] = (
                labels.get(label, 0)
                + int(item["total_traffic"])
            )

        result = [
            {"label": label, "total_traffic": total}
            for label, total in labels.items()
        ]

        result.sort(
            key=lambda item: item["total_traffic"],
            reverse=True
        )

        return {
            "status": "success",
            "total_labels": len(result),
            "data": result
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/sources")
def get_source_distribution():
    try:
        data = get_summary_data()
        sources = {}

        for item in data:
            source = item["source_file"]
            sources[source] = (
                sources.get(source, 0)
                + int(item["total_traffic"])
            )

        result = [
            {"source_file": source, "total_traffic": total}
            for source, total in sources.items()
        ]

        result.sort(
            key=lambda item: item["total_traffic"],
            reverse=True
        )

        return {
            "status": "success",
            "total_sources": len(result),
            "data": result
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/traffic")
def get_traffic(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    label: str | None = None
):
    try:
        offset = (page - 1) * page_size

        query = (
            supabase
            .table("network_traffic")
            .select(
                "id,label,source_file,created_at",
                count="exact"
            )
        )

        if label:
            query = query.eq("label", label)

        response = (
            query
            .order("id")
            .range(offset, offset + page_size - 1)
            .execute()
        )

        return {
            "status": "success",
            "page": page,
            "page_size": page_size,
            "total_data": response.count,
            "data": response.data
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
