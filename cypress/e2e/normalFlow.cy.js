const baseUrl = 'http://localhost:5000';

describe('Normal Flows - UC-1 to UC-5', () => {

  it('UC-1: register new user with valid details', () => {
    
    cy.register('thedarklord', 'User 1', 'thedarklord');
    cy.url().should('include', '/login');
    

    cy.login('thedarklord', 'thedarklord');
    cy.deleteAccount();
  });

  it('UC-2: login with valid credentials', () => {
    
    cy.register('thedarklord', 'User 1', 'thedarklord');
    cy.login('thedarklord', 'thedarklord');

    cy.visit('/');
    cy.deleteAccount();
  });

  it('UC-3: create a new blog with valid data', () => {
 
    cy.register('thedarklord', 'User 1', 'thedarklord');
    cy.login('thedarklord', 'thedarklord');
    
    cy.visit('/blogs/create');
    cy.get('[data-testid="blog-title"]').type('dark lords blog');
    cy.get('[data-testid="blog-content"]').type('dark lords content');
    cy.get('[data-testid="blog-submit"]').click();
    
    cy.url().should('eq', `${baseUrl}/`);
    cy.contains('dark lords blog').should('exist');
    
    cy.visit('/');
    cy.deleteAccount();
  });

  it('UC-4: read a blog from the list', () => {
    
    cy.register('thedarklord', 'User 1', 'thedarklord');
    cy.login('thedarklord', 'thedarklord');
    
    cy.visit('/blogs/create');
    
    cy.get('[data-testid="blog-title"]').type('dark lords blog');
    cy.get('[data-testid="blog-content"]').type('dark lords content');
    cy.get('[data-testid="blog-submit"]').click();

    cy.visit('/');
    cy.contains('dark lords blog').click();
    cy.get('.blog-body').should('contain', 'dark lords content');
    
    cy.visit('/');
    cy.deleteAccount();
  });

  it('UC-5: delete own blog', () => {

    cy.register('thedarklord', 'User 1', 'thedarklord');
    cy.login('thedarklord', 'thedarklord');
    
    cy.visit('/blogs/create');
    cy.get('[data-testid="blog-title"]').type('dark lords blog');
    cy.get('[data-testid="blog-content"]').type('dark lords content');
    cy.get('[data-testid="blog-submit"]').click();
    
    cy.visit('/');
    cy.contains('dark lords blog').click();
    cy.get('.blog-actions button').contains('Delete').click({force: true});
    cy.on('window:confirm', () => true);
    cy.visit('/');
    cy.contains('dark lords blog').should('not.exist');
    
    cy.visit('/');
    cy.deleteAccount();
  });

});
