import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

// La forme des données renvoyées par ton API Flask (GET /comptes)
export interface Compte {
  type_compte: string;
  solde: number;
}

export interface ReponseComptes {
  statut: string;
  client_id: number;
  email: string;
  comptes: Compte[];
}

@Injectable({ providedIn: 'root' })
export class CompteService {
  private http = inject(HttpClient);
  private apiUrl = 'http://localhost:5000';

  // Appelle GET http://localhost:5000/comptes?email=...
  getComptes(email: string): Observable<ReponseComptes> {
    return this.http.get<ReponseComptes>(`${this.apiUrl}/comptes`, {
      params: { email },
    });
  }
}
