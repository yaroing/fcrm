import { Component, type ErrorInfo, type ReactNode } from "react";

interface Props {
  children: ReactNode;
}
interface State {
  hasError: boolean;
}

/**
 * Capture les erreurs de rendu pour éviter l'écran blanc : affiche un message
 * dégradé avec une action de rechargement plutôt que de casser toute la SPA.
 */
export default class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false };

  static getDerivedStateFromError(): State {
    return { hasError: true };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    // En production, brancher ici un service de suivi des erreurs.
    console.error("Erreur de rendu capturée :", error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="container" style={{ marginTop: "4rem" }}>
          <div className="card center">
            <h1>Une erreur est survenue</h1>
            <p className="muted">
              Désolé, un problème est survenu lors de l'affichage de cette page.
            </p>
            <p className="muted" style={{ marginBottom: "1.5rem" }}>
              Sorry, something went wrong while displaying this page.
            </p>
            <button className="btn" onClick={() => window.location.assign("/")}>
              Retour à l'accueil / Back to home
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
