import { lazy } from 'react';

export const routes = {
    Home: () => import('./pages/Home.jsx'),
    About: () => import('./pages/About.jsx'),
    Login: () => import('./pages/Login.jsx'),
    Signup: () => import('./pages/Signup.jsx'),
    GitHubCallback: () => import('./pages/GitHubCallback.jsx'),
    MicrosoftCallback: () => import('./pages/MicrosoftCallback.jsx'),
    AdminPanel: () => import('./pages/AdminPanel.jsx'),
    Dashboard: () => import('./pages/Dashboard.jsx'),
    Scan: () => import('./pages/Scan.jsx'),
    Cases: () => import('./pages/CaseManagement.jsx'),
    Reports: () => import('./pages/Reports.jsx'),
    Security: () => import('./pages/Security.jsx'),
};

export const Home = lazy(routes.Home);
export const About = lazy(routes.About);
export const Login = lazy(routes.Login);
export const Signup = lazy(routes.Signup);
export const GitHubCallback = lazy(routes.GitHubCallback);
export const MicrosoftCallback = lazy(routes.MicrosoftCallback);
export const AdminPanel = lazy(routes.AdminPanel);
export const Dashboard = lazy(routes.Dashboard);
export const Scan = lazy(routes.Scan);
export const Cases = lazy(routes.Cases);
export const Reports = lazy(routes.Reports);
export const Security = lazy(routes.Security);

export const prefetchRoute = (routeName) => {
    if (routes[routeName]) {
        console.log(`🚀 Pre-fetching route: ${routeName}`);
        routes[routeName]();
    }
};
