// Support file - imported before each test file


Cypress.Commands.add('register', (username, displayName, password) => {
  cy.visit('/register');
  cy.get('[data-testid="register-username"]').type(username);
  cy.get('[data-testid="register-displayname"]').type(displayName);
  cy.get('[data-testid="register-password"]').type(password);
  cy.get('[data-testid="register-submit"]').click();
});

Cypress.Commands.add('login', (username, password) => {
  cy.visit('/login');
  cy.get('[data-testid="login-username"]').type(username);
  cy.get('[data-testid="login-password"]').type(password);
  cy.get('[data-testid="login-submit"]').click();
});


Cypress.Commands.add('deleteAccount', () => {
  cy.contains('Delete Account').click();
  cy.on('window:confirm', () => true);
});