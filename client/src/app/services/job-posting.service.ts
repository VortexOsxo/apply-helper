import { HttpClient } from '@angular/common/http';
import { inject, Service } from '@angular/core';
import { Observable } from 'rxjs';
import { Company, JobPosting } from '../models/job-posting';

@Service()
export class JobPostingService {
  private readonly http = inject(HttpClient);

  getPostings(): Observable<JobPosting[]> {
    return this.http.get<JobPosting[]>('/job-postings');
  }

  getPosting(id: number): Observable<JobPosting> {
    return this.http.get<JobPosting>(`/job-postings/${id}`);
  }

  getCompanies(): Observable<Company[]> {
    return this.http.get<Company[]>('/companies');
  }

  create(
    company_name: string,
    description: string,
    role: string,
    source_link: string,
    salary_range: string | null,
  ): Observable<JobPosting> {
    return this.http.post<JobPosting>('/job-postings', {
      company_name,
      description,
      role,
      source_link,
      salary_range,
    });
  }
}
