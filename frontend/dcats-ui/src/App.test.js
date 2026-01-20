import React from 'react';
import { render, screen } from '@testing-library/react';
import App from './App';


// and to prevent actual network calls during tests
jest.mock('axios', () => ({
  create: jest.fn(() => ({
    interceptors: {
      request: { use: jest.fn(), eject: jest.fn() },
      response: { use: jest.fn(), eject: jest.fn() }
    },
    get: jest.fn(() => Promise.resolve({ data: {} })),
    post: jest.fn(() => Promise.resolve({ data: {} })),
    put: jest.fn(() => Promise.resolve({ data: {} })),
    delete: jest.fn(() => Promise.resolve({ data: {} })),
  })),
  defaults: { headers: { common: {} } },
}));

// Mock react-toastify to avoid portal issues or unnecessary output
jest.mock('react-toastify', () => ({
  ToastContainer: () => <div>ToastContainer</div>,
  toast: {
    success: jest.fn(),
    error: jest.fn(),
    warn: jest.fn(),
    info: jest.fn()
  }
}));

test('renders app without crashing', async () => {
  render(<App />);

  // Check for basic navigation element to confirm render
  // "Home" link in Breadcrumbs or Navbar
  const homeElements = screen.getAllByText(/Home/i);
  expect(homeElements.length).toBeGreaterThan(0);
});
