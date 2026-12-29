import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, OnInit, signal } from '@angular/core';
import { form, FormField, pattern, required } from '@angular/forms/signals';
import { RouterLink } from '@angular/router';
import { ApplyQuestion } from '../../models/apply-question';
import { ApplyQuestionService } from '../../services/apply-question.service';

@Component({
  selector: 'app-apply-questions',
  imports: [FormField, RouterLink],
  templateUrl: './apply-questions.html',
  styleUrl: '../common/apply-questions.scss',
})
export class ApplyQuestions implements OnInit {
  private readonly questionService = inject(ApplyQuestionService);
  private readonly model = signal({ statement: '', answer: '' });

  readonly questionForm = form(this.model, (path) => {
    required(path.statement);
    pattern(path.statement, /[\s\S]*\S[\s\S]*/);
    required(path.answer);
    pattern(path.answer, /[\s\S]*\S[\s\S]*/);
  });
  readonly questions = signal<ApplyQuestion[]>([]);
  readonly isLoading = signal(true);
  readonly isSubmitting = signal(false);
  readonly loadError = signal('');
  readonly submitError = signal('');
  readonly successMessage = signal('');

  ngOnInit(): void {
    this.loadQuestions();
  }

  loadQuestions(): void {
    this.isLoading.set(true);
    this.loadError.set('');
    this.questionService.getQuestions().subscribe({
      next: (questions) => {
        this.questions.set([...questions].reverse());
        this.isLoading.set(false);
      },
      error: (error: unknown) => {
        this.loadError.set(
          error instanceof HttpErrorResponse && error.status === 0
            ? 'Unable to reach the server. Please try again.'
            : 'Could not load your questions. Please try again.',
        );
        this.isLoading.set(false);
      },
    });
  }

  createQuestion(event: Event): void {
    event.preventDefault();
    this.questionForm.statement().markAsTouched();
    this.questionForm.answer().markAsTouched();
    if (this.questionForm().invalid() || this.isSubmitting() || this.isLoading() || this.loadError()) return;

    this.isSubmitting.set(true);
    this.submitError.set('');
    this.successMessage.set('');
    const { statement, answer } = this.model();
    this.questionService.create(statement.trim(), answer.trim()).subscribe({
      next: (question) => {
        this.questions.update((questions) => [question, ...questions]);
        this.questionForm().reset({ statement: '', answer: '' });
        this.successMessage.set('Question created.');
        this.isSubmitting.set(false);
      },
      error: (error: unknown) => {
        this.submitError.set(
          error instanceof HttpErrorResponse && error.status === 0
            ? 'Unable to reach the server. Please try again.'
            : 'Could not create the question. Please try again.',
        );
        this.isSubmitting.set(false);
      },
    });
  }
}
