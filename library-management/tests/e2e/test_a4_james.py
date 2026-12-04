import re
import uuid

from playwright.sync_api import expect

a_book = {"title":"E2E Book", "author":"Test1", "isbn":"999", "total_copies":"3"}

def unique(name):
    return f"{name}-{uuid.uuid4().hex[:8]}"

def data_rows(page):
    return page.locator("tr", has=page.locator("td"))

def add_book_in_ui(page, **override):
    book = {**a_book, **override}
    page.goto("/ui/books")
    page.fill('input[name="title"]', book["title"])
    page.fill('input[name="author"]', book["author"])
    page.fill('input[name="isbn"]', book["isbn"])
    page.fill('input[name="total_copies"]', book["total_copies"])
    page.get_by_role("button", name="Add Book").click()

##FEATURE: ADD BOOK THROUGH THE WEB FORM

def test_add_book_appears_in_table_with_correct_copies(page):
    title = unique("E2E Book")
    add_book_in_ui(page, title=title)
    expect(page).to_have_url(re.compile(r"/ui/books$"))
    row = data_rows(page).filter(has_text=title)
    expect(row).to_have_count(1)
    cells = row.locator("td")
    expect(cells.nth(1)).to_have_text(title)
    expect(cells.nth(2)).to_have_text("Test1")
    expect(cells.nth(3)).to_have_text("999")
    expect(cells.nth(4)).to_have_text("3")
    expect(cells.nth(5)).to_have_text("3")
    page.reload()
    expect(data_rows(page).filter(has_text=title)).to_have_count(1)
    books = page.request.get("/books").json()
    saved = [b for b in books if b["title"] == title]
    assert len(saved) == 1
    assert saved[0]["total_copies"] == 3
    assert saved[0]["available_copies"] == 3

##FEATURE: CHECK OUT A BOOK THAT DOES NOT EXIST

def test_checkout_unknown_book_creates_no_loan(page):
    page.goto("/ui/loans")
    rows_before = data_rows(page).count()
    loans_before = len(page.request.get("/loans").json())
    page.fill('input[name="book_id"]', "999999")
    page.fill('input[name="member_id"]', "999999")
    page.get_by_role("button", name="Check Out").click()
    expect(page).to_have_url(re.compile(r"/ui/loans$"))
    expect(data_rows(page)).to_have_count(rows_before)
    loans = page.request.get("/loans").json()
    assert len(loans) == loans_before
    assert all(loan["book_id"] != 999999 for loan in loans)
