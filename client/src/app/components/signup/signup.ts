import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../../services/auth.service';

const PASSWORD_PATTERN = /^(?=.*[A-Za-z])(?=.*\d)(?=.*[^\w\s])\S+$/;

@Component({
  selector: 'app-signup',
  imports: [ReactiveFormsModule, RouterLink],
  templateUrl: './signup.html',
  styleUrl: '../common/auth-page.scss',
})
export class Signup {
  private readonly formBuilder = inject(FormBuilder);
  private readonly authService = inject(AuthService);
  private readonly router = inject(Router);

  readonly form = this.formBuilder.nonNullable.group({
    pseudonym: ['', [Validators.required, Validators.maxLength(50)]],
    email: ['', [Validators.required, Validators.email, Validators.maxLength(512)]],
    password: [
      '',
      [
        Validators.required,
        Validators.minLength(8),
        Validators.maxLength(100),
        Validators.pattern(PASSWORD_PATTERN),
      ],
    ],
  });

  readonly isSubmitting = signal(false);
  readonly errorMessage = signal('');
  readonly fieldErrors = signal<Record<string, string>>({});

  onSubmit(): void {
    this.form.markAllAsTouched();

    if (this.form.invalid || this.isSubmitting()) {
      this.errorMessage.set('');
      return;
    }

    this.isSubmitting.set(true);
    this.errorMessage.set('');
    this.fieldErrors.set({});
    const { pseudonym, email, password } = this.form.getRawValue();

    this.authService.signup(pseudonym, email, password).subscribe({
      next: () => {
        this.isSubmitting.set(false);
        void this.router.navigateByUrl('/home');
      },
      error: (error: unknown) => {
        this.isSubmitting.set(false);
        this.setServerFieldErrors(error);
        this.errorMessage.set(this.getErrorMessage(error));
      },
    });
  }

  clearFieldError(field: 'pseudonym' | 'email' | 'password'): void {
    this.fieldErrors.update((errors) => {
      const next = { ...errors };
      delete next[field];
      return next;
    });
  }

  getFieldError(field: 'pseudonym' | 'email' | 'password'): string {
    const serverError = this.fieldErrors()[field];
    if (serverError) {
      return serverError;
    }

    const control = this.form.controls[field];
    if (!control.touched && !control.dirty) {
      return '';
    }

    if (control.hasError('required')) {
      if (field === 'pseudonym') return 'Username is required.';
      if (field === 'email') return 'Email address is required.';
      return 'Password is required.';
    }
    if (control.hasError('maxlength')) {
      if (field === 'pseudonym') return 'Username must be 50 characters or fewer.';
      if (field === 'email') return 'Email address must be 512 characters or fewer.';
      return 'Password must be 100 characters or fewer.';
    }
    if (control.hasError('email')) {
      return 'Enter a valid email address.';
    }
    if (control.hasError('minlength')) {
      return 'Password must be at least 8 characters.';
    }
    if (control.hasError('pattern')) {
      return 'Password must include a letter, number, and symbol.';
    }

    return '';
  }

  private setServerFieldErrors(error: unknown): void {
    if (!(error instanceof HttpErrorResponse) || error.status !== 400 || typeof error.error !== 'object' || error.error === null) {
      return;
    }

    const fieldErrors: Record<string, string> = {};
    for (const field of ['pseudonym', 'email', 'password'] as const) {
      if (field in error.error) {
        const value = (error.error as Record<string, unknown>)[field];
        if (typeof value === 'string') {
          fieldErrors[field] = value;
        } else if (Array.isArray(value) && typeof value[0] === 'string') {
          fieldErrors[field] = value[0];
        } else if (field === 'pseudonym') {
          fieldErrors[field] = 'That username is already in use.';
        } else if (field === 'email') {
          fieldErrors[field] = 'That email address is already registered.';
        } else {
          fieldErrors[field] = 'Use at least 8 characters, including a letter, a number, and a symbol.';
        }
      }
    }
    this.fieldErrors.set(fieldErrors);
  }

  private getErrorMessage(error: unknown): string {
    if (!(error instanceof HttpErrorResponse)) {
      return 'Account creation failed. Please try again.';
    }

    if (error.status === 0) {
      return 'Unable to reach the sign-up service. Please try again.';
    }

    if (error.status === 400 && typeof error.error === 'object' && error.error !== null) {
      if ('pseudonym' in error.error) {
        return '';
      }
      if ('email' in error.error) {
        return '';
      }
      if ('password' in error.error) {
        return '';
      }
    }

    return 'Account creation failed. Please try again.';
  }
}
