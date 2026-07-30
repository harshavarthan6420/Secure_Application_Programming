const baseUrl = 'http://localhost:5000';

describe('Alternate Flows - UC-1 to UC-5', () => {

  it('UC-1: cannot register with existing username', () => {
    
    cy.register('thedarklord', 'User One', 'thedarklord');
    

    cy.visit('/register');
    cy.get('[data-testid="register-username"]').type('thedarklord');
    cy.get('[data-testid="register-displayname"]').type('User Two');
    cy.get('[data-testid="register-password"]').type('Password456!');
    cy.get('[data-testid="register-submit"]').click();
    
    cy.contains('already exists').should('exist');
    cy.url().should('include', '/register');
    
    cy.login('thedarklord', 'thedarklord');
    cy.deleteAccount();
  });

  it('UC-2: wrong password shows error on login', () => {

    
    cy.register('thedarklord', 'Login User', 'thedarklord');
    
    cy.login('thedarklord', 'password');
    cy.url().should('include', '/login');
    
    cy.login('thedarklord', 'thedarklord');
    cy.deleteAccount();
  });

  it('UC-3: create blog requires title and content', () => {
    
    cy.register('thedarklord', 'User One', 'thedarklord');
    cy.login('thedarklord', 'thedarklord');
    
    cy.visit('/blogs/create');
    cy.get('[data-testid="blog-content"]').type('example content');
    cy.get('[data-testid="blog-submit"]').click();
    

    cy.url().should('include', '/blogs/create');
    
    cy.visit('/');
    cy.deleteAccount();
  });


  it('UC-5: user cannot delete someone else\'s blog', () => {

    cy.register('thedarklord', 'User1', 'thedarklord');
    cy.login('thedarklord', 'thedarklord');

    cy.visit('/blogs/create');
    cy.get('[data-testid="blog-title"]').type('dark lords blog');
    cy.get('[data-testid="blog-content"]').type('dark lords content');
    cy.get('[data-testid="blog-submit"]').click();
    

    cy.contains('Logout').click();

    cy.register('harry', 'User2', 'harry');
    cy.login('harry', 'harry');


    cy.visit('/');
    cy.contains('dark lords blog').click();
    
    cy.contains('Delete').should('not.exist');
    
    cy.visit('/');
    cy.contains('dark lords blog').should('exist');
    
    cy.visit('/');
    cy.deleteAccount();
    cy.login('thedarklord', 'thedarklord')
    cy.deleteAccount();
  });

});
