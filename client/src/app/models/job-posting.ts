export interface Company {
  id: number;
  name: string;
}

export interface JobPosting {
  id: number;
  company_id: number;
  description: string;
  role: string;
  source_link: string;
  salary_range: string | null;
  date_logged: string;
}
