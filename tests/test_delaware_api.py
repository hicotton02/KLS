from __future__ import annotations

import httpx
import pytest
from urllib.parse import parse_qs

from app.delaware_api import DelawareApiClient, delaware_grid_display_code
from app.settings import get_settings


def test_fetch_year_bills_uses_every_page_of_the_requested_assembly(monkeypatch) -> None:
    settings = get_settings()
    api = DelawareApiClient(settings)
    api.close()

    monkeypatch.setattr("app.delaware_api.DELAWARE_LEGISLATION_PAGE_SIZE", 1)
    pages = [
            {
                "AssemblyNumber": 153,
                "LegislationDisplayCode": "HB 270 w/ HA 1 + SA 1",
                "LongTitle": "AN ACT TO AMEND TITLE 29 OF THE DELAWARE CODE RELATING TO CAPITAL PROJECTS.",
                "Synopsis": "Makes a narrow administrative change and updates capital projects.",
                "LegislationId": 142808,
                "IntroductionDateTime": "/Date(1769126400000)/",
            },
            {
                "AssemblyNumber": 153,
                "LegislationDisplayCode": "SB 10",
                "LongTitle": "AN ACT TO AMEND TITLE 18 OF THE DELAWARE CODE.",
                "Synopsis": "Adjusts insurance coverage standards.",
                "LegislationId": 142900,
                "IntroductionDateTime": "2026-02-01T08:00:00",
            },
    ]

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.url.path == "/json/AllLegislation/GetAllLegislation"
        form = parse_qs(request.content.decode())
        assert form["selectedGA"] == ["153"]
        assert "selectedLegislationTypeId" not in form
        offset = int(form["skip"][0])
        assert form["page"] == [str(offset + 1)]
        return httpx.Response(200, json={"Total": 2, "Data": [pages[offset]]})

    api.client = httpx.Client(
        base_url=settings.delaware_site_base,
        follow_redirects=True,
        transport=httpx.MockTransport(handler),
    )

    try:
        items = api.fetch_year_bills(2026)
    finally:
        api.close()

    assert [item["billNum"] for item in items] == ["HB270", "SB10"]
    assert items[0]["detailPath"] == "https://legis.delaware.gov/BillDetail?legislationId=142808"
    assert items[0]["catchTitle"] == "AN ACT TO AMEND TITLE 29 OF THE DELAWARE CODE RELATING TO CAPITAL PROJECTS."
    assert items[0]["lastActionDate"] == "2026-01-22"


@pytest.mark.parametrize(("raw", "expected"), [
    ("HB 1 -HA 1", "HB 1"),
    ("HB 24 SA 1 w/ HA 1", "HB 24"),
    ("HS 1 for HB 62 w/ HA 1", "HS 1 for HB 62"),
    ("HA 10 to SS 1 for SB 300", "HA 10 to SS 1 for SB 300"),
])
def test_delaware_grid_preserves_bill_identity_without_amendment_notes(raw, expected):
    assert delaware_grid_display_code(raw) == expected


@pytest.mark.parametrize("defect", ["short", "wrong-assembly", "duplicate", "total-changed"])
def test_fetch_year_bills_rejects_incomplete_or_wrong_scope(monkeypatch, defect) -> None:
    monkeypatch.setattr("app.delaware_api.DELAWARE_LEGISLATION_PAGE_SIZE", 1)
    api = DelawareApiClient(get_settings())
    api.close()
    first = {"AssemblyNumber": 153, "LegislationId": 101, "LegislationDisplayCode": "HB 1"}

    def handler(request: httpx.Request) -> httpx.Response:
        if parse_qs(request.content.decode())["page"] == ["1"]:
            return httpx.Response(200, json={"Total": 2, "Data": [first]})
        second = {"AssemblyNumber": 153, "LegislationId": 102, "LegislationDisplayCode": "HB 2"}
        if defect == "wrong-assembly":
            second["AssemblyNumber"] = 154
        return httpx.Response(200, json={
            "Total": 3 if defect == "total-changed" else 2,
            "Data": [] if defect == "short" else [first if defect == "duplicate" else second],
        })

    with httpx.Client(base_url=api.settings.delaware_site_base, transport=httpx.MockTransport(handler)) as client:
        api.client = client
        with pytest.raises(ValueError, match="Delaware"):
            api.fetch_year_bills(2026)


def test_fetch_bill_detail_extracts_documents_actions_and_related_amendments() -> None:
    settings = get_settings()
    api = DelawareApiClient(settings)
    api.close()

    main_detail_html = """
    <html><body>
      <h2>House Bill 270</h2>
      <section class="section-short">
        <h3 class="section-head">Progress</h3>
        <div class="info-horizontal">
          <div class="info-group">
            <label class="info-label">Status:</label>
            <div class="info-value">Signed 1/30/26</div>
          </div>
          <div class="info-group">
            <label class="info-label">What typically happens next?</label>
            <div class="info-value">Becomes effective upon date of signature of the Governor or upon date specified</div>
          </div>
        </div>
      </section>
      <section class="section-short">
        <h3 class="section-head">Details</h3>
        <div class="info-horizontal">
          <div class="info-group">
            <label class="info-label">Introduced on:</label>
            <div class="info-value">1/22/26</div>
          </div>
          <div class="info-group">
            <label class="info-label">Primary Sponsor:</label>
            <div class="info-value"><a href="/members/1">Heffernan</a></div>
          </div>
          <div class="info-group">
            <label class="info-label">Long Title:</label>
            <div class="info-value">AN ACT TO AMEND THE LAWS OF DELAWARE RELATING TO CAPITAL IMPROVEMENTS.</div>
          </div>
          <div class="info-group">
            <label class="info-label">Original Synopsis:</label>
            <div class="info-value">This Act makes several capital project updates.</div>
          </div>
        </div>
      </section>
      <section class="section-short">
        <h3 class="section-head">Text</h3>
        <div class="info-horizontal">
          <div class="info-group">
            <label class="info-label">Original / Not Amended:</label>
            <div class="info-value">
              <a href="/json/BillDetail/GenerateHtmlDocument?legislationId=142808&amp;legislationTypeId=1&amp;docTypeId=2&amp;legislationName=HB270">View HTML</a>
              <a href="/json/BillDetail/GetPdfDocument?fileAttachmentId=652282">View PDF</a>
            </div>
          </div>
        </div>
      </section>
      <section class="section-short">
        <h3 class="section-head">Session Laws</h3>
        <div class="info-horizontal">
          <div class="info-group">
            <label class="info-label">Session Law:</label>
            <div class="info-value">
              <a href="/json/BillDetail/GenerateHtmlDocumentSessionLaw?sessionLawId=142808&amp;docTypeId=13&amp;sessionLawName=chp233">View HTML</a>
            </div>
          </div>
        </div>
      </section>
    </body></html>
    """
    amendment_detail_html = """
    <html><body>
      <h2>Senate Amendment 1 to Senate Bill 283</h2>
      <section class="section-short">
        <h3 class="section-head">Progress</h3>
        <div class="info-horizontal">
          <div class="info-group">
            <label class="info-label">Status:</label>
            <div class="info-value">Introduced 4/21/26</div>
          </div>
        </div>
      </section>
      <section class="section-short">
        <h3 class="section-head">Text</h3>
        <div class="info-horizontal">
          <div class="info-group">
            <label class="info-label">Original / Not Amended:</label>
            <div class="info-value">
              <a href="/json/BillDetail/GenerateHtmlDocument?legislationId=143130&amp;legislationTypeId=1&amp;docTypeId=2&amp;legislationName=SA1">View HTML</a>
            </div>
          </div>
        </div>
      </section>
    </body></html>
    """

    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "GET" and request.url.path == "/BillDetail":
            legislation_id = request.url.params.get("legislationId")
            if legislation_id == "142808":
                return httpx.Response(200, text=main_detail_html, request=request)
            if legislation_id == "143130":
                return httpx.Response(200, text=amendment_detail_html, request=request)
        if request.method == "POST" and request.url.path.endswith("/GetRecentReportsByLegislationId"):
            return httpx.Response(
                200,
                json={
                    "Data": [
                        {
                            "ActionDescription": "Introduced and Assigned to Capital Infrastructure Committee in House",
                            "OccuredAtDateTime": "1/22/26",
                        },
                        {
                            "ActionDescription": "Signed by Governor",
                            "OccuredAtDateTime": "1/30/26",
                        },
                    ]
                },
                request=request,
            )
        if request.method == "POST" and request.url.path.endswith("/GetVotingReportsByLegislationId"):
            return httpx.Response(
                200,
                json={
                    "Data": [
                        {
                            "ChamberName": "House",
                            "RollCallResultTypeName": "Passed",
                            "TakenAtDateTime": "2026-01-28T20:41:27.57Z",
                            "YesTotal": 41,
                            "NoTotal": 0,
                        }
                    ]
                },
                request=request,
            )
        if request.method == "POST" and request.url.path.endswith("/GetRelatedAmendmentsByLegislationId"):
            return httpx.Response(
                200,
                json={
                    "Data": [
                        {
                            "AmendmentLegislationId": 143130,
                            "ShortAmendmentCode": "SA 1",
                            "AmendmentCode": "SA 1 to SB 283",
                            "PublicStatusName": "Introduced",
                            "PrimarySponsorShortName": "Pinkney",
                            "AmendmentOrder": "1",
                            "AmendmentDepth": 1,
                        }
                    ]
                },
                request=request,
            )
        raise AssertionError(f"Unexpected request: {request.method} {request.url}")

    api.client = httpx.Client(
        base_url=settings.delaware_site_base,
        follow_redirects=True,
        transport=httpx.MockTransport(handler),
    )

    try:
        detail = api.fetch_bill_detail(
            "https://legis.delaware.gov/BillDetail?legislationId=142808",
            {"billNum": "HB270", "displayCode": "HB 270", "legislationId": 142808, "synopsis": "This Act makes several capital project updates."},
        )
    finally:
        api.close()

    assert detail["bill"] == "HB270"
    assert detail["billStatus"] == "Signed 1/30/26"
    assert detail["lastAction"] == "Signed by Governor"
    assert detail["lastActionDate"] == "2026-01-30"
    assert detail["chapter"] == "233"
    assert detail["currentVersionPath"].endswith("legislationName=HB270")
    assert detail["introduced"].endswith("legislationName=HB270")
    assert detail["sponsor"] == "Heffernan"
    assert detail["amendments"][0]["amendmentNumber"] == "SA 1"
    assert detail["amendments"][0]["status"] == "Introduced 4/21/26"
    assert detail["amendments"][0]["documentUrl"].endswith("legislationName=SA1")


def test_fetch_bill_detail_falls_back_when_gateway_blocks_the_page() -> None:
    settings = get_settings()
    api = DelawareApiClient(settings)
    api.close()

    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "GET" and request.url.path == "/BillDetail":
            return httpx.Response(
                403,
                text="<html><body><h1>403 Forbidden</h1><hr><center>Microsoft-Azure-Application-Gateway/v2</center></body></html>",
                request=request,
            )
        if request.method == "POST" and request.url.path.endswith("/GetRecentReportsByLegislationId"):
            return httpx.Response(
                200,
                json={
                    "Data": [
                        {
                            "ActionDescription": "Introduced in House",
                            "OccuredAtDateTime": "4/22/26",
                        }
                    ]
                },
                request=request,
            )
        if request.method == "POST" and request.url.path.endswith("/GetVotingReportsByLegislationId"):
            return httpx.Response(200, json={"Data": []}, request=request)
        if request.method == "POST" and request.url.path.endswith("/GetRelatedAmendmentsByLegislationId"):
            return httpx.Response(200, json={"Data": []}, request=request)
        raise AssertionError(f"Unexpected request: {request.method} {request.url}")

    api.client = httpx.Client(
        base_url=settings.delaware_site_base,
        follow_redirects=True,
        transport=httpx.MockTransport(handler),
    )

    try:
        detail = api.fetch_bill_detail(
            "https://legis.delaware.gov/BillDetail?legislationId=143159",
            {
                "billNum": "HA1TOHB306",
                "displayCode": "HA 1 to HB 306",
                "legislationId": 143159,
                "catchTitle": "This Amendment adds a safe harbor.",
                "billTitle": "This Amendment adds a safe harbor.",
                "synopsis": "This Amendment adds a safe harbor.",
            },
        )
    finally:
        api.close()

    assert detail["bill"] == "HA1TOHB306"
    assert detail["lastAction"] == "Introduced in House"
    assert detail["lastActionDate"] == "2026-04-22"
    assert detail["currentVersionPath"] is None


def test_fetch_public_document_text_treats_forbidden_document_as_unavailable() -> None:
    settings = get_settings()
    api = DelawareApiClient(settings)
    api.close()

    api.client = httpx.Client(
        base_url=settings.delaware_site_base,
        follow_redirects=True,
        transport=httpx.MockTransport(lambda request: httpx.Response(403, text="forbidden", request=request)),
    )

    try:
        text = api.fetch_public_document_text("/json/BillDetail/GenerateHtmlDocument?legislationId=1")
    finally:
        api.close()

    assert text == ""
