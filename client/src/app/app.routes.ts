import { Routes } from '@angular/router';
import { authGuard } from './guards/auth.guard';

export const routes: Routes = [
  { path: '', pathMatch: 'full', redirectTo: 'job-postings' },
  {
    path: 'questions/:id',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./components/apply-question-detail/apply-question-detail').then(
        (module) => module.ApplyQuestionDetail,
      ),
    title: 'Application question | Apply Helper',
  },
  {
    path: 'questions',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./components/apply-questions/apply-questions').then(
        (module) => module.ApplyQuestions,
      ),
    title: 'Application questions | Apply Helper',
  },
  {
    path: 'job-postings/new',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./components/job-posting/job-posting').then((module) => module.JobPosting),
    title: 'Create job posting | Apply Helper',
  },
  {
    path: 'job-postings/:id',
    canActivate: [authGuard],
    loadComponent: () =>
      import('./components/job-posting-detail/job-posting-detail').then(
        (module) => module.JobPostingDetail,
      ),
    title: 'Job posting | Apply Helper',
  },
  {
    path: 'job-postings',
    canActivate: [authGuard],
    loadComponent: () => import('./components/home/home').then((module) => module.Home),
    title: 'Job postings | Apply Helper',
  },
  { path: 'home', pathMatch: 'full', redirectTo: 'job-postings' },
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
