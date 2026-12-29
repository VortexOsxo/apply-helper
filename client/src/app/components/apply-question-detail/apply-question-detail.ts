import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, OnInit, signal } from '@angular/core';
import { form, FormField, pattern, required } from '@angular/forms/signals';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { ApplyQuestion } from '../../models/apply-question';
import { ApplyQuestionService } from '../../services/apply-question.service';

@Component({
  selector: 'app-apply-question-detail',
  imports: [FormField, RouterLink],
  templateUrl: './apply-question-detail.html',
  styleUrl: '../common/apply-questions.scss',
})
export class ApplyQuestionDetail implements OnInit {
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  private readonly questionService = inject(ApplyQuestionService);
  private readonly model = signal({ answer: '' });

  readonly answerForm = form(this.model, (path) => {
    required(path.answer);
    pattern(path.answer, /[\s\S]*\S[\s\S]*/);
  });
  readonly question = signal<ApplyQuestion | null>(null);
  readonly isLoading = signal(true);
  readonly isSaving = signal(false);
  readonly isDeleting = signal(false);
  readonly loadError = signal('');
  readonly actionError = signal('');
  readonly deleteError = signal('');
  readonly statusMessage = signal('');

  ngOnInit(): void {
    this.loadQuestion();
  }

  loadQuestion(): void {
    this.isLoading.set(true);
    this.loadError.set('');
    const id = Number(this.route.snapshot.paramMap.get('id'));
    if (!Number.isSafeInteger(id) || id <= 0) {
      this.loadError.set('This question could not be found.');
      this.isLoading.set(false);
      return;
    }

    this.questionService.getQuestions().subscribe({
      next: (questions) => {
        const question = questions.find((item) => item.id === id);
        if (question) {
          this.question.set(question);
          this.answerForm().reset({ answer: question.answer });
        } else {
          this.loadError.set('This question could not be found.');
        }
        this.isLoading.set(false);
      },
      error: (error: unknown) => {
        this.loadError.set(
          error instanceof HttpErrorResponse && error.status === 0
            ? 'Unable to reach the server. Please try again.'
            : 'Could not load this question. Please try again.',
        );
        this.isLoading.set(false);
      },
    });
  }

  saveAnswer(event: Event): void {
    event.preventDefault();
    this.answerForm.answer().markAsTouched();
    const question = this.question();
    if (!question || this.answerForm().invalid() || this.isSaving() || this.isDeleting()) return;

    this.isSaving.set(true);
    this.actionError.set('');
    this.statusMessage.set('');
    this.questionService.updateAnswer(question.id, this.model().answer.trim()).subscribe({
      next: (updated) => {
        this.question.set(updated);
        this.answerForm().reset({ answer: updated.answer });
        this.statusMessage.set('Answer saved.');
        this.isSaving.set(false);
      },
      error: (error: unknown) => {
        this.actionError.set(this.getActionError(error, 'save the answer'));
        this.isSaving.set(false);
      },
    });
  }

  async copyAnswer(): Promise<void> {
    const question = this.question();
    if (!question) return;
    this.actionError.set('');
    this.statusMessage.set('');
    try {
      await navigator.clipboard.writeText(question.answer);
      this.statusMessage.set('Saved answer copied.');
    } catch {
      this.actionError.set('Could not copy the answer. Please copy it manually.');
    }
  }

  openDeleteDialog(dialog: HTMLDialogElement): void {
    if (!this.question() || this.isSaving() || this.isDeleting()) return;
    this.deleteError.set('');
    dialog.showModal();
  }

  cancelDelete(event: Event): void {
    if (this.isDeleting()) event.preventDefault();
  }

  deleteQuestion(): void {
    const question = this.question();
    if (!question || this.isSaving() || this.isDeleting()) return;

    this.isDeleting.set(true);
    this.actionError.set('');
    this.deleteError.set('');
    this.statusMessage.set('');
    this.questionService.delete(question.id).subscribe({
      next: () => {
        void this.router.navigate(['/questions']);
      },
      error: (error: unknown) => {
        this.deleteError.set(this.getActionError(error, 'delete the question'));
        this.isDeleting.set(false);
      },
    });
  }

  private getActionError(error: unknown, action: string): string {
    if (error instanceof HttpErrorResponse && error.status === 0) {
      return 'Unable to reach the server. Please try again.';
    }
    if (error instanceof HttpErrorResponse && error.status === 404) {
      return 'This question could not be found. It may have been deleted.';
    }
    return `Could not ${action}. Please try again.`;
  }
}
