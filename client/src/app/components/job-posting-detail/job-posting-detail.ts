import { DatePipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, OnInit, signal } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { forkJoin } from 'rxjs';
import { JobPosting } from '../../models/job-posting';
import { JobPostingService } from '../../services/job-posting.service';

interface PostingDetail {
  companyName: string;
  description: string;
  role: string;
  sourceLink: string;
  salaryRange: string | null;
  dateLogged: string;
}

@Component({
  selector: 'app-job-posting-detail',
  imports: [DatePipe, RouterLink],
  templateUrl: './job-posting-detail.html',
  styleUrl: './job-posting-detail.scss',
})
export class JobPostingDetail implements OnInit {
  private readonly route = inject(ActivatedRoute);
  private readonly jobPostingService = inject(JobPostingService);

  readonly posting = signal<PostingDetail | null>(null);
  readonly isLoading = signal(true);
  readonly errorMessage = signal('');

  ngOnInit(): void {
    this.loadPosting();
  }

  loadPosting(): void {
    this.isLoading.set(true);
    this.errorMessage.set('');
    this.posting.set(null);

    const postingId = Number(this.route.snapshot.paramMap.get('id'));
    if (!Number.isSafeInteger(postingId) || postingId <= 0) {
      this.isLoading.set(false);
      this.errorMessage.set('This job posting could not be found.');
      return;
    }

    forkJoin({
      posting: this.jobPostingService.getPosting(postingId),
      companies: this.jobPostingService.getCompanies(),
    }).subscribe({
      next: ({ posting, companies }) => {
        const companyName = companies.find((company) => company.id === posting.company_id)?.name;
        this.posting.set(this.toPostingDetail(posting, companyName));
        this.isLoading.set(false);
      },
      error: (error: unknown) => {
        this.isLoading.set(false);
        this.errorMessage.set(this.getErrorMessage(error));
      },
    });
  }

  private toPostingDetail(posting: JobPosting, companyName: string | undefined): PostingDetail {
    return {
      companyName: companyName ?? 'Unknown company',
      description: posting.description,
      role: posting.role,
      sourceLink: posting.source_link,
      salaryRange: posting.salary_range,
      dateLogged: posting.date_logged,
    };
  }

  private getErrorMessage(error: unknown): string {
    if (error instanceof HttpErrorResponse && error.status === 0) {
      return 'Unable to reach the server. Please try again.';
    }
    if (error instanceof HttpErrorResponse && error.status === 404) {
      return 'This job posting could not be found.';
    }
    return 'Could not load this job posting. Please try again.';
  }
}
