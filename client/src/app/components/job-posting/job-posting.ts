import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, OnInit, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { JobPosting as JobPostingModel } from '../../models/job-posting';
import { JobPostingService } from '../../services/job-posting.service';

@Component({
  selector: 'app-job-posting',
  imports: [ReactiveFormsModule, RouterLink],
  templateUrl: './job-posting.html',
  styleUrl: './job-posting.scss',
})
export class JobPosting implements OnInit {
  private readonly formBuilder = inject(FormBuilder);
  private readonly jobPostingService = inject(JobPostingService);

  readonly form = this.formBuilder.nonNullable.group({
    companyName: ['', [Validators.required, Validators.maxLength(255), Validators.pattern(/\S/)]],
    role: ['', [Validators.required, Validators.maxLength(255), Validators.pattern(/\S/)]],
    sourceLink: ['', [Validators.required, Validators.pattern(/\S/)]],
    salaryRange: ['', [Validators.maxLength(255)]],
    description: ['', [Validators.required, Validators.maxLength(10000), Validators.pattern(/\S/)]],
  });
  readonly companies = signal<string[]>([]);
  readonly isSubmitting = signal(false);
  readonly errorMessage = signal('');
  readonly createdPosting = signal<JobPostingModel | null>(null);

  ngOnInit(): void {
    this.jobPostingService.getCompanies().subscribe({
      next: (companies) => this.companies.set(companies.map((company) => company.name)),
      error: () => {
        this.companies.set([]);
      },
    });
  }

  onSubmit(): void {
    this.form.markAllAsTouched();

    if (this.form.invalid || this.isSubmitting()) {
      return;
    }

    this.isSubmitting.set(true);
    this.errorMessage.set('');
    this.createdPosting.set(null);
    const { companyName, role, sourceLink, salaryRange, description } = this.form.getRawValue();

    this.jobPostingService.create(
      companyName.trim(),
      description.trim(),
      role.trim(),
      sourceLink.trim(),
      salaryRange.trim() || null,
    ).subscribe({
      next: (posting) => {
        this.isSubmitting.set(false);
        this.createdPosting.set(posting);
        this.form.reset();
      },
      error: (error: unknown) => {
        this.isSubmitting.set(false);
        this.errorMessage.set(this.getErrorMessage(error));
      },
    });
  }

  getFieldError(field: 'companyName' | 'role' | 'sourceLink' | 'salaryRange' | 'description'): string {
    const control = this.form.controls[field];
    if (!control.touched && !control.dirty) {
      return '';
    }
    if (control.hasError('required')) {
      if (field === 'companyName') return 'Company name is required.';
      if (field === 'role') return 'Role is required.';
      if (field === 'sourceLink') return 'Source link is required.';
      return 'Job description is required.';
    }
    if (control.hasError('maxlength')) {
      if (field === 'companyName') return 'Company name must be 255 characters or fewer.';
      if (field === 'role') return 'Role must be 255 characters or fewer.';
      if (field === 'salaryRange') return 'Salary range must be 255 characters or fewer.';
      return 'Job description must be 10,000 characters or fewer.';
    }
    if (control.hasError('pattern')) {
      if (field === 'companyName') return 'Company name cannot be only whitespace.';
      if (field === 'role') return 'Role cannot be only whitespace.';
      if (field === 'sourceLink') return 'Source link cannot be only whitespace.';
      return 'Job description cannot be only whitespace.';
    }
    return '';
  }

  private getErrorMessage(error: unknown): string {
    if (error instanceof HttpErrorResponse && error.status === 0) {
      return 'Unable to reach the server. Please try again.';
    }
    return 'Could not create the job posting. Please try again.';
  }
}
