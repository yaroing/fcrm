import { describe, it, expect } from "vitest";
import { landingFor } from "./landing";

describe("landingFor", () => {
  it("dirige chaque rôle vers une page accessible", () => {
    expect(landingFor("ADMIN")).toBe("/admin/dashboard");
    expect(landingFor("SUPERVISEUR")).toBe("/admin/dashboard");
    expect(landingFor("GESTIONNAIRE")).toBe("/admin/feedbacks");
    expect(landingFor("PSEA_FOCAL_POINT")).toBe("/admin/psea");
    expect(landingFor("AGENT_TERRAIN")).toBe("/admin/intake");
  });
});
