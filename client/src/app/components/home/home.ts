import { DatePipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, OnInit, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { forkJoin } from 'rxjs';
import { JobPosting } from '../../models/job-posting';
import { JobPostingService } from '../../services/job-posting.service';

interface PostingView {
  id: number;
  companyName: string;
  description: string;
  role: string;
  salaryRange: string | null;
  dateLogged: string;
}

@Component({
  selector: 'app-home',
  imports: [DatePipe, RouterLink],
  templateUrl: './home.html',
  styleUrl: './home.scss',
})
export class Home implements OnInit {
  private readonly jobPostingService = inject(JobPostingService);

  readonly postings = signal<PostingView[]>([]);
  readonly isLoading = signal(true);
  readonly errorMessage = signal('');

  ngOnInit(): void {
    this.loadPostings();
  }

  loadPostings(): void {
    this.isLoading.set(true);
    this.errorMessage.set('');

    forkJoin({
      postings: this.jobPostingService.getPostings(),
      companies: this.jobPostingService.getCompanies(),
    }).subscribe({
      next: ({ postings, companies }) => {
        const companyNames = new Map(companies.map((company) => [company.id, company.name]));
        this.postings.set(
          [...postings]
            .reverse()
            .map((posting: JobPosting) => ({
              id: posting.id,
              companyName: companyNames.get(posting.company_id) ?? 'Unknown company',
              description: posting.description,
              role: posting.role,
              salaryRange: posting.salary_range,
              dateLogged: posting.date_logged,
            })),
        );
        this.isLoading.set(false);
      },
      error: (error: unknown) => {
        this.isLoading.set(false);
        this.errorMessage.set(
          error instanceof HttpErrorResponse && error.status === 0
            ? 'Unable to reach the server. Please try again.'
            : 'Could not load your job postings. Please try again.',
        );
      },
    });
  }
}
