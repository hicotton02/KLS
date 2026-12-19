from __future__ import annotations

import httpx
import pytest

from app.settings import get_settings
from app.southcarolina_api import SouthCarolinaApiClient


def test_fetch_year_bills_collects_house_and_senate_introductions() -> None:
    settings = get_settings()
    api = SouthCarolinaApiClient(settings)
    api.close()

    house_index = """
    <html><body>
      <a href="/sess126_2025-2026/hintro26/20260113.htm">Tuesday, January 13, 2026</a>
    </body></html>
    """
    senate_index = """
    <html><body>
      <a href="/sess126_2025-2026/sintro26/20260203.htm">Tuesday, February 3, 2026</a>
    </body></html>
    """
    house_intro = """
    <html><body>
      <a href="/billsearch.php?billnumbers=4563&session=126&summary=B">H. 4563</a> (<a href="/sess126_2025-2026/bills/4563.docx">Word</a> version) -- Reps. Long and Oremus: A HOUSE RESOLUTION TO HONOR SOMETHING.
      <p>Next block</p>
    </body></html>
    """
    senate_intro = """
    <html><body>
      <a href="/billsearch.php?billnumbers=1106&session=126&summary=B">S. 1106</a> (<a href="/sess126_2025-2026/bills/1106.docx">Word</a> version) -- Senators Alexander and Rice: A BILL TO REQUIRE DISCLOSURES.
      <p>Next block</p>
    </body></html>
    """

    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path.endswith("/sessphp/hintros.php"):
            return httpx.Response(200, text=house_index, request=request)
        if path.endswith("/sessphp/sintros.php"):
            return httpx.Response(200, text=senate_index, request=request)
        if path.endswith("/sess126_2025-2026/hintro26/20260113.htm"):
            return httpx.Response(200, text=house_intro, request=request)
        if path.endswith("/sess126_2025-2026/sintro26/20260203.htm"):
            return httpx.Response(200, text=senate_intro, request=request)
        raise AssertionError(f"Unexpected request: {request.method} {request.url}")

    api.client = httpx.Client(
        base_url=settings.south_carolina_site_base,
        follow_redirects=True,
        transport=httpx.MockTransport(handler),
    )

    try:
        items = api.fetch_year_bills(2026)
    finally:
        api.close()

    assert [item["billNum"] for item in items] == ["H4563", "S1106"]
    assert items[0]["catchTitle"] == "A HOUSE RESOLUTION TO HONOR SOMETHING."
    assert items[1]["sponsor"] == "Senators Alexander and Rice"
    assert items[0]["detailPath"] == "https://www.scstatehouse.gov/sess126_2025-2026/bills/4563.htm"


def test_fetch_year_bills_rejects_index_after_session_rollover() -> None:
    settings = get_settings()
    api = SouthCarolinaApiClient(settings)
    api.close()

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/digest/digest_final_2026.pdf":
            return httpx.Response(404)
        assert request.url.path in ("/sessphp/hintros.php", "/sessphp/sintros.php")
        return httpx.Response(200, text='''
            <h2>2027 Introductions</h2>
            <a href="/sess127_2027-2028/hintro27/20270112.htm">January 12</a>
        ''')

    api.client = httpx.Client(base_url=settings.south_carolina_site_base, transport=httpx.MockTransport(handler))
    try:
        with pytest.raises(ValueError, match="returned no bill records for 2026"):
            api.fetch_year_bills(2026)
    finally:
        api.close()


def test_final_digest_keeps_carryover_introductions_and_excludes_other_years() -> None:
    api = SouthCarolinaApiClient(get_settings())
    text = """
SENATE - Session 126 (2025-2026)
S 0126 (Rat # 0011, Act # 0004)  General Bill, By JohnsonS 0126
A BILL TO BE CONSIDERED.
01/14/25 Senate Introduced and read first time SJ-82
03/20/26 House Introduced and read first time HJ-14
04/28/26 Governor Signed
S 0127  Resolution, By MasseyS 0127
A SENATE RESOLUTION FROM THE PRIOR YEAR.
01/14/25 Senate Introduced and adopted SJ-24
HOUSE - Session 126 (2025-2026)
H 5538  General Bill, By PopeH 5538
A BILL TO UPDATE BANKING RULES.
05/06/26 House Introduced and read first time HJ-29
"""
    try:
        items = api._parse_digest_bills(text, 2026, 126, "2025-2026")
        with pytest.raises(ValueError, match="missing the house bill section"):
            api._parse_digest_bills(text.replace("HOUSE - Session 126 (2025-2026)", ""), 2026, 126, "2025-2026")
    finally:
        api.close()

    assert [item["billNum"] for item in items] == ["S126", "H5538"]
    assert items[0]["lastActionDate"] == "2026-04-28"
    assert items[0]["chapter"] == "Act 4"
    assert items[1]["billTitle"] == "A BILL TO UPDATE BANKING RULES."
    assert items[1]["detailPath"].endswith("/sess126_2025-2026/bills/5538.htm")


def test_fetch_bill_detail_reads_status_cover_sheet() -> None:
    settings = get_settings()
    api = SouthCarolinaApiClient(settings)
    api.close()

    detail_html = """
    <html><body>
      <div class="statusCoverSheet WordSection1">
        <p style="text-align: center;"><span style="font-weight: bold;">South Carolina General Assembly</span><br>126th Session, 2025-2026</p>
        <p>Download <a href="4563.docx">This Bill</a> in Microsoft Word Format</p>
        <p style="font-weight: bold;">H. 4563</p>
        <p style="font-weight: bold;">STATUS INFORMATION</p>
        <p>House Resolution<br>Sponsors: Reps. Long, Oremus and White<br>Document Path: LC-0174AHB-AHB26.docx<br></p>
        <p>Introduced in the House on January 13, 2026<br>Currently residing in the House<br></p>
        Summary: House Rules, Standing Committee membership
        <p style="font-weight: bold;">HISTORY OF LEGISLATIVE ACTIONS</p>
        <table>
          <tr><th>Date</th><th>Body</th><th>Action Description with journal page number</th></tr>
          <tr><td>12/16/2025</td><td>House</td><td>Prefiled</td></tr>
          <tr><td>1/13/2026</td><td>House</td><td>Introduced (House Journal-page 23)</td></tr>
          <tr><td>1/20/2026</td><td>House</td><td>Member(s) request name added as sponsor: White</td></tr>
        </table>
      </div>
    </body></html>
    """

    api.client = httpx.Client(
        base_url=settings.south_carolina_site_base,
        follow_redirects=True,
        transport=httpx.MockTransport(lambda request: httpx.Response(200, text=detail_html, request=request)),
    )

    try:
        detail = api.fetch_bill_detail(
            "https://www.scstatehouse.gov/sess126_2025-2026/bills/4563.htm",
            {"billNum": "H4563", "billTitle": "House Rules, Standing Committee membership"},
        )
    finally:
        api.close()

    assert detail["bill"] == "H4563"
    assert detail["catchTitle"] == "House Rules, Standing Committee membership"
    assert detail["sponsor"] == "Reps. Long, Oremus and White"
    assert detail["lastAction"] == "Member(s) request name added as sponsor: White"
    assert detail["lastActionDate"] == "2026-01-20"
    assert detail["introduced"].endswith("/sess126_2025-2026/bills/4563.docx")
    assert detail["currentVersionPath"].endswith("/sess126_2025-2026/bills/4563.htm")
    assert len(detail["billActions"]) == 3
