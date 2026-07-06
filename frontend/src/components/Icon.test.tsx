import { describe, it, expect } from "vitest";
import { render } from "@testing-library/react";
import Icon from "./Icon";

describe("Icon", () => {
  it("rend un élément SVG", () => {
    const { container } = render(<Icon name="search" />);
    const svg = container.querySelector("svg");
    expect(svg).toBeTruthy();
    expect(svg?.querySelectorAll("path").length).toBeGreaterThan(0);
  });
});
