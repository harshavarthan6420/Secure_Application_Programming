# Cypress Testing Setup

## Installation
Cypress has been installed as a dev dependency. To install it locally:

```bash
npm install
```

## Running Tests

### Open Cypress Test Runner (Interactive)
```bash
npm run test:open
```

### Run Tests in Headless Mode
```bash
npm test
```

## Test Files

### 1. `cypress/e2e/auth.cy.js`
- Tests user registration
- Tests user login
- Tests duplicate username handling
- Tests invalid login attempts

### 2. `cypress/e2e/blogs.cy.js`
- Tests blog creation
- Tests blog display
- Tests login requirement for blog creation
- Tests logout functionality

### 3. `cypress/e2e/security.cy.js`
- Tests XSS protection
- Tests CSRF token presence
- Tests authorization (users can't delete others' blogs)

## Custom Commands

The following custom commands are available in `cypress/support/commands.js`:

- `cy.login(username, password)` - Log in a user
- `cy.register(username, displayName, password)` - Register a new user
- `cy.createBlog(title, content)` - Create a new blog post
- `cy.logout()` - Log out the current user

## Configuration

The Cypress configuration is in `cypress.config.js`:
- Base URL: `http://localhost:5000`
- Viewport: 1280x720
- Command timeout: 10 seconds

## Requirements

Before running tests:
1. Ensure Flask app is running on `http://localhost:5000`
2. Node.js and npm are installed
3. Run `npm install` to install dependencies

## Example Test Run

```bash
# Start Flask app in one terminal
python app.py

# Run Cypress tests in another terminal
npm test
```

## Notes

- Tests use isolated user accounts to avoid conflicts
- Each test creates its own data and should be independent
- For security tests, the app's protection mechanisms are verified
