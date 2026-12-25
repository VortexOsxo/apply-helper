import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-login',
  imports: [ReactiveFormsModule, RouterLink],
  templateUrl: './login.html',
  styleUrl: '../common/auth-page.scss',
})
export class Login {
  private readonly formBuilder = inject(FormBuilder);
  private readonly authService = inject(AuthService);
  private readonly router = inject(Router);

  readonly form = this.formBuilder.nonNullable.group({
    pseudonym: ['', [Validators.required, Validators.maxLength(50)]],
    password: ['', Validators.required],
  });
  readonly isSubmitting = signal(false);
  readonly errorMessage = signal('');

  onSubmit(): void {
    if (this.form.invalid || this.isSubmitting()) {
      return;
    }

    this.isSubmitting.set(true);
    this.errorMessage.set('');
    const { pseudonym, password } = this.form.getRawValue();

    this.authService.login(pseudonym, password).subscribe({
      next: () => {
        this.isSubmitting.set(false);
        void this.router.navigateByUrl('/home');
      },
      error: (error: unknown) => {
        this.errorMessage.set(this.getErrorMessage(error));
        this.isSubmitting.set(false);
      },
    });
  }

  private getErrorMessage(error: unknown): string {
    if (error instanceof HttpErrorResponse && error.status === 401) {
      return 'The pseudonym or password is incorrect.';
    }

    if (error instanceof HttpErrorResponse && error.status === 0) {
      return 'Unable to reach the server. Please try again.';
    }

    return 'Sign-in failed. Please try again.';
  }
}
