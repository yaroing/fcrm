import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import StatusBadge from "./StatusBadge";

describe("StatusBadge", () => {
  it("affiche le libellé traduit du statut", () => {
    render(<StatusBadge status="RECU" />);
    expect(screen.getByText("Reçu")).toBeInTheDocument();
  });

  it("applique la classe de variante du statut", () => {
    const { container } = render(<StatusBadge status="CLOTURE" />);
    expect(container.querySelector(".badge--CLOTURE")).toBeTruthy();
  });
});
