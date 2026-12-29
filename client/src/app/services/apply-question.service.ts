import { HttpClient } from '@angular/common/http';
import { inject, Service } from '@angular/core';
import { Observable } from 'rxjs';
import { ApplyQuestion } from '../models/apply-question';

@Service()
export class ApplyQuestionService {
  private readonly http = inject(HttpClient);

  getQuestions(): Observable<ApplyQuestion[]> {
    return this.http.get<ApplyQuestion[]>('/apply-questions');
  }

  create(statement: string, answer: string): Observable<ApplyQuestion> {
    return this.http.post<ApplyQuestion>('/apply-questions', { statement, answer });
  }

  updateAnswer(id: number, answer: string): Observable<ApplyQuestion> {
    return this.http.patch<ApplyQuestion>(`/apply-questions/${id}`, { answer });
  }

  delete(id: number): Observable<void> {
    return this.http.delete<void>(`/apply-questions/${id}`);
  }
}
