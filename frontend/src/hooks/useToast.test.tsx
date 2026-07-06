import { describe, it, expect } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { ToastProvider, useToast } from "./useToast";

function Trigger() {
  const { toast } = useToast();
  return <button onClick={() => toast("Action réussie", "success")}>go</button>;
}

describe("useToast", () => {
  it("affiche un toast dans une région aria-live", () => {
    render(
      <ToastProvider>
        <Trigger />
      </ToastProvider>,
    );
    fireEvent.click(screen.getByText("go"));
    const toast = screen.getByText("Action réussie");
    expect(toast).toBeInTheDocument();
    expect(toast.closest(".toast-region")?.getAttribute("aria-live")).toBe("polite");
  });
});
