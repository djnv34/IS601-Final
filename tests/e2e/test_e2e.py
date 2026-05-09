# tests/e2e/test_e2e.py

import time
import pytest  # Import the pytest framework for writing and running tests

# The following decorators and functions define E2E tests for the FastAPI calculator application.


@pytest.mark.e2e
def test_hello_world(page, fastapi_server):
    """
    Test that the homepage displays "Hello World".

    This test verifies that when a user navigates to the homepage of the application,
    the main header (`<h1>`) correctly displays the text "Hello World". This ensures
    that the server is running and serving the correct template.
    """
    page.goto('http://localhost:8000')
    assert page.inner_text('h1') == 'Hello World'


@pytest.mark.e2e
def test_calculator_add(page, fastapi_server):
    """
    Test the addition functionality of the calculator.

    This test simulates a user performing an addition operation using the calculator
    on the frontend. It fills in two numbers, clicks the "Add" button, and verifies
    that the result displayed is correct.
    """
    page.goto('http://localhost:8000')

    page.fill('#a', '10')
    page.fill('#b', '5')

    page.click('button:text("Add")')

    page.wait_for_function(
        "document.querySelector('#result') && document.querySelector('#result').innerText !== ''"
    )
    assert page.inner_text('#result') == 'Calculation Result: 15'


@pytest.mark.e2e
def test_calculator_divide_by_zero(page, fastapi_server):
    """
    Test the divide by zero functionality of the calculator.

    This test simulates a user attempting to divide a number by zero using the calculator.
    It fills in the numbers, clicks the "Divide" button, and verifies that the appropriate
    error message is displayed.
    """
    page.goto('http://localhost:8000')

    page.fill('#a', '10')
    page.fill('#b', '0')

    page.click('button:text("Divide")')

    page.wait_for_function(
        "document.querySelector('#result') && document.querySelector('#result').innerText !== ''"
    )
    assert page.inner_text('#result') == 'Error: Cannot divide by zero!'


# ---------------------------------------------------
# AUTHENTICATION TESTS FOR REGISTRATION AND LOGIN
# ---------------------------------------------------


@pytest.mark.e2e
def test_register_success(page, fastapi_server):
    """
    Test successful user registration.

    This test simulates a user filling out the registration form with valid data.
    It verifies that the application responds with a success message and stores the JWT.
    """
    unique = str(int(time.time()))

    page.goto("http://localhost:8000/register")

    page.fill("#username", f"dariel_{unique}")
    page.fill("#email", f"dariel_{unique}@example.com")
    page.fill("#password", "secret123")
    page.fill("#confirmPassword", "secret123")

    page.click("button:text('Register')")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText !== ''"
    )
    assert "Registration successful" in page.inner_text("#message")


@pytest.mark.e2e
def test_register_short_password(page, fastapi_server):
    """
    Test registration failure with a short password.

    This test ensures that the front-end validation prevents weak passwords
    and displays an appropriate error message.
    """
    unique = str(int(time.time()))

    page.goto("http://localhost:8000/register")

    page.fill("#username", f"dariel_short_{unique}")
    page.fill("#email", f"dariel_short_{unique}@example.com")
    page.fill("#password", "123")
    page.fill("#confirmPassword", "123")

    page.click("button:text('Register')")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText !== ''"
    )
    assert "Password must be at least 6 characters." in page.inner_text("#message")


@pytest.mark.e2e
def test_login_success(page, fastapi_server):
    """
    Test successful user login.

    This test first registers a new user, then attempts to log in with valid credentials.
    It verifies that the login process succeeds and returns a success message.
    """
    unique = str(int(time.time()))

    # Register user first
    page.goto("http://localhost:8000/register")

    page.fill("#username", f"dariel_login_{unique}")
    page.fill("#email", f"dariel_login_{unique}@example.com")
    page.fill("#password", "secret123")
    page.fill("#confirmPassword", "secret123")

    page.click("button:text('Register')")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText !== ''"
    )

    # Then login
    page.goto("http://localhost:8000/login")

    page.fill("#email", f"dariel_login_{unique}@example.com")
    page.fill("#password", "secret123")

    page.click("button:text('Login')")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText !== ''"
    )
    assert "Login successful" in page.inner_text("#message")


@pytest.mark.e2e
def test_login_wrong_password(page, fastapi_server):
    """
    Test login failure with incorrect password.

    This test verifies that the application correctly rejects invalid login attempts
    and displays an error message.
    """
    unique = str(int(time.time()))

    # Register user first
    page.goto("http://localhost:8000/register")

    page.fill("#username", f"dariel_wrong_{unique}")
    page.fill("#email", f"dariel_wrong_{unique}@example.com")
    page.fill("#password", "secret123")
    page.fill("#confirmPassword", "secret123")

    page.click("button:text('Register')")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText !== ''"
    )

    # Attempt login with wrong password
    page.goto("http://localhost:8000/login")

    page.fill("#email", f"dariel_wrong_{unique}@example.com")
    page.fill("#password", "wrongpass")

    page.click("button:text('Login')")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText !== ''"
    )
    assert "Invalid credentials" in page.inner_text("#message")


# ---------------------------------------------------
# CALCULATION BREAD TESTS
# ---------------------------------------------------


@pytest.mark.e2e
def test_calculation_bread_flow(page, fastapi_server):
    """
    Test full BREAD flow for calculations from the front-end.

    This test registers a user, stores the JWT, opens the calculations page,
    adds a calculation, verifies it appears, updates it, and then deletes it.
    """
    unique = str(int(time.time()))

    # Register user first so the JWT is stored in localStorage.
    page.goto("http://localhost:8000/register")

    page.fill("#username", f"bread_user_{unique}")
    page.fill("#email", f"bread_user_{unique}@example.com")
    page.fill("#password", "secret123")
    page.fill("#confirmPassword", "secret123")

    page.click("button:text('Register')")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText !== ''"
    )
    assert "Registration successful" in page.inner_text("#message")

    # Open the calculations page.
    page.goto("http://localhost:8000/calculations-page")

    # Add a calculation.
    page.fill("#a", "10")
    page.fill("#b", "5")
    page.select_option("#type", "Add")
    page.click("button:text('Add Calculation')")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText.includes('added')"
    )

    assert "Calculation added successfully." in page.inner_text("#message")
    assert "15" in page.inner_text("#calculationsList")

    # Update the calculation.
    page.fill("input[id^='a-']", "20")
    page.fill("input[id^='b-']", "5")
    page.select_option("select[id^='type-']", "Sub")
    page.click("button:text('Update')")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText.includes('updated')"
    )

    assert "Calculation updated successfully." in page.inner_text("#message")
    assert "15" in page.inner_text("#calculationsList")

    # Delete the calculation.
    page.click("button:text('Delete')")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText.includes('deleted')"
    )

    assert "Calculation deleted successfully." in page.inner_text("#message")


@pytest.mark.e2e
def test_calculations_requires_login(page, fastapi_server):
    """
    Test that the calculations page shows a login warning when no JWT token exists.

    This test clears localStorage, opens the calculations page, and verifies
    that the user is told to log in before using calculation features.
    """
    page.goto("http://localhost:8000/login")
    page.evaluate("localStorage.clear()")

    page.goto("http://localhost:8000/calculations-page")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText !== ''"
    )

    assert "You must login first." in page.inner_text("#message")
    
    # ---------------------------------------------------
# PROFILE AND PASSWORD CHANGE TESTS
# ---------------------------------------------------


@pytest.mark.e2e
def test_profile_update_and_password_change(page, fastapi_server):
    """
    Test profile update and password change from the front-end.

    This test registers a user, opens the profile page, updates profile info,
    changes the password, and confirms the user can log in with the new password.
    """
    unique = str(int(time.time()))

    # Register user first so the JWT is stored in localStorage.
    page.goto("http://localhost:8000/register")

    page.fill("#username", f"profile_e2e_{unique}")
    page.fill("#email", f"profile_e2e_{unique}@example.com")
    page.fill("#password", "secret123")
    page.fill("#confirmPassword", "secret123")

    page.click("button:text('Register')")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText !== ''"
    )

    assert "Registration successful" in page.inner_text("#message")

    # Open the profile page.
    page.goto("http://localhost:8000/profile")

    page.wait_for_selector("#username")

    # Update profile information.
    page.fill("#username", f"profile_updated_{unique}")
    page.fill("#email", f"profile_updated_{unique}@example.com")

    page.click("button:text('Update Profile')")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText.includes('Profile updated')"
    )

    assert "Profile updated successfully" in page.inner_text("#message")

    # Change password.
    page.fill("#currentPassword", "secret123")
    page.fill("#newPassword", "newsecret123")

    page.click("button:text('Change Password')")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText.includes('Password changed')"
    )

    assert "Password changed successfully" in page.inner_text("#message")

    # Clear old token and confirm user can log in with the new password.
    page.evaluate("localStorage.clear()")

    page.goto("http://localhost:8000/login")

    page.fill("#email", f"profile_updated_{unique}@example.com")
    page.fill("#password", "newsecret123")

    page.click("button:text('Login')")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText !== ''"
    )

    assert "Login successful" in page.inner_text("#message")


@pytest.mark.e2e
def test_profile_requires_login(page, fastapi_server):
    """
    Test that the profile page shows a login warning when no JWT token exists.

    This test clears localStorage, opens the profile page, and verifies
    that the user is told to log in before using profile features.
    """
    page.goto("http://localhost:8000/login")
    page.evaluate("localStorage.clear()")

    page.goto("http://localhost:8000/profile")

    page.wait_for_function(
        "document.querySelector('#message') && document.querySelector('#message').innerText !== ''"
    )

    assert "You must login first." in page.inner_text("#message")
    