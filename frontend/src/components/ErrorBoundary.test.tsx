import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import ErrorBoundary from "./ErrorBoundary";

function Bomb(): never {
  throw new Error("boom");
}

describe("ErrorBoundary", () => {
  it("affiche un message dégradé au lieu de planter", () => {
    // React journalise l'erreur capturée : on silence la console pour le test.
    const spy = vi.spyOn(console, "error").mockImplementation(() => {});
    render(
      <ErrorBoundary>
        <Bomb />
      </ErrorBoundary>,
    );
    expect(screen.getByText(/une erreur est survenue/i)).toBeInTheDocument();
    spy.mockRestore();
  });

  it("affiche normalement les enfants sans erreur", () => {
    render(
      <ErrorBoundary>
        <p>contenu ok</p>
      </ErrorBoundary>,
    );
    expect(screen.getByText("contenu ok")).toBeInTheDocument();
  });
});
