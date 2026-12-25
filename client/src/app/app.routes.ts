import { Routes } from '@angular/router';
import { authGuard } from './guards/auth.guard';

export const routes: Routes = [
  { path: '', pathMatch: 'full', redirectTo: 'home' },
  {
    path: 'home',
    canActivate: [authGuard],
    loadComponent: () => import('./components/home/home').then((module) => module.Home),
    title: 'Home | Apply Helper',
  },
  {
    path: 'login',
    loadComponent: () => import('./components/login/login').then((module) => module.Login),
    title: 'Sign in | Apply Helper',
  },
  {
    path: 'signup',
    loadComponent: () => import('./components/signup/signup').then((module) => module.Signup),
    title: 'Create account | Apply Helper',
  },
];
