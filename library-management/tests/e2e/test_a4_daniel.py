import re
import uuid

from playwright.sync_api import expect


def unique(name):
    return f"{name}-{uuid.uuid4().hex[:8]}"


def row_with(page, text):
    # Rows with <td> cells only, so header rows are never matched.
    return page.locator("tr", has=page.locator("td")).filter(has_text=text)


def add_member(page, name, email):
    page.goto("/ui/members")
    page.get_by_label("Name").fill(name)
    page.get_by_label("Email").fill(email)
    page.get_by_role("button", name="Add Member").click()


def add_book(page, title, copies):
    page.goto("/ui/books")
    page.get_by_label("Title").fill(title)
    page.get_by_label("Author").fill("Daniel Test Author")
    page.get_by_label("ISBN").fill("12345")
    page.get_by_label("Total Copies").fill(str(copies))
    page.get_by_role("button", name="Add Book").click()


def available_copies(page, title):
    page.get_by_role("link", name="Books", exact=True).click()
    return row_with(page, title).locator("td").nth(5)


# WORKFLOW: borrow a book and return it (success)

def test_checkout_and_return_updates_loan_and_available_copies(page):
    name, title = unique("Borrower"), unique("Borrowed Book")

    add_member(page, name, "borrower@example.com")
    member_row = row_with(page, name)
    expect(member_row).to_have_count(1)
    member_id = member_row.locator("td").first.inner_text()

    add_book(page, title, copies=2)
    book_row = row_with(page, title)
    expect(book_row).to_have_count(1)
    book_id = book_row.locator("td").first.inner_text()

    page.get_by_role("link", name="Loans", exact=True).click()
    page.get_by_label("Book ID").fill(book_id)
    page.get_by_label("Member ID").fill(member_id)
    page.get_by_role("button", name="Check Out").click()
    expect(page).to_have_url(re.compile(r"/ui/loans$"))

    # This test's book is new, so its only loan is the one just created.
    loans = page.locator("tr", has=page.locator(f"td:nth-child(2):text-is('{book_id}')"))
    expect(loans).to_have_count(1)
    expect(loans.locator("td").nth(2)).to_have_text(member_id)
    expect(loans.locator("td").nth(5)).to_have_text("-")
    expect(available_copies(page, title)).to_have_text("1")

    page.get_by_role("link", name="Loans", exact=True).click()
    loans.get_by_role("button", name="Return").click()
    expect(loans.locator("td").nth(5)).to_have_text(re.compile(r"^\d{4}-\d{2}-\d{2}$"))
    expect(loans.get_by_role("button", name="Return")).to_have_count(0)
    expect(available_copies(page, title)).to_have_text("2")


# WORKFLOW: register a member with a malformed email (error)

def test_add_member_with_invalid_email_is_rejected(page):
    name = unique("Bad Email")
    add_member(page, name, "not-an-email")

    # The browser blocks the form: the email field is invalid, shows a
    # validation message, and the typed text is still there (no reload).
    email = page.get_by_label("Email")
    expect(page.locator("input[name='email']:invalid")).to_have_count(1)
    assert email.evaluate("el => el.validationMessage") != ""
    expect(email).to_have_value("not-an-email")

    # Nothing was saved, even after loading the page again.
    page.goto("/ui/members")
    expect(page.get_by_role("heading", name="Members", exact=True)).to_be_visible()
    expect(row_with(page, name)).to_have_count(0)
