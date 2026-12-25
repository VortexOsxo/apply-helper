import { HttpClient } from '@angular/common/http';
import { inject, Service, signal } from '@angular/core';
import { Observable, tap } from 'rxjs';
import { User } from '../models/user';


interface LoginResponse {
  token: string;
  user: User;
}

const TOKEN_STORAGE_KEY = 'apply-helper-auth-token';

@Service()
export class AuthService {
  private readonly http = inject(HttpClient);
  readonly token = signal<string | null>(sessionStorage.getItem(TOKEN_STORAGE_KEY));

  login(pseudonym: string, password: string): Observable<LoginResponse> {
    return this.http.post<LoginResponse>('/auth/login', { pseudonym, password }).pipe(
      tap((response) => this.storeToken(response)),
    );
  }

  signup(pseudonym: string, email: string, password: string): Observable<LoginResponse> {
    return this.http.post<LoginResponse>('/auth/signup', { pseudonym, email, password }).pipe(
      tap((response) => this.storeToken(response)),
    );
  }

  private storeToken({ token }: LoginResponse): void {
    sessionStorage.setItem(TOKEN_STORAGE_KEY, token);
    this.token.set(token);
  }
}
