import { Component, inject, signal } from '@angular/core';
import { CurrencyPipe } from '@angular/common';
import { CompteService, Compte } from './compte.service';

@Component({
  selector: 'app-root',
  imports: [CurrencyPipe],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App {
  private compteService = inject(CompteService);

  // Les "signals" sont des variables que la page surveille : quand elles changent, l'affichage se met à jour
  protected readonly comptes = signal<Compte[]>([]);
  protected readonly erreur = signal('');
  protected readonly emailCherche = signal('');

  protected rechercher(email: string) {
    const emailPropre = email.trim();
    if (!emailPropre) {
      this.erreur.set("Entre un email d'abord.");
      return;
    }

    this.erreur.set('');
    this.comptes.set([]);
    this.emailCherche.set('');

    this.compteService.getComptes(emailPropre).subscribe({
      next: (reponse) => {
        this.comptes.set(reponse.comptes);
        this.emailCherche.set(reponse.email);
      },
      error: (err) => {
        // err.error.erreur = le message renvoyé par ton API Flask, s'il y en a un
        this.erreur.set(err.error?.erreur ?? "Impossible de joindre l'API. Elle est bien lancée ?");
      },
    });
  }
}
