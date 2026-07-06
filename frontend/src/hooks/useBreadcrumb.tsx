import { createContext, useContext, useEffect, useState, type ReactNode } from "react";

interface BreadcrumbCtx {
  extra: string | null;
  setExtra: (v: string | null) => void;
}

const Ctx = createContext<BreadcrumbCtx | undefined>(undefined);

export function BreadcrumbProvider({ children }: { children: ReactNode }) {
  const [extra, setExtra] = useState<string | null>(null);
  return <Ctx.Provider value={{ extra, setExtra }}>{children}</Ctx.Provider>;
}

export function useBreadcrumb() {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error("useBreadcrumb must be used within BreadcrumbProvider");
  return ctx;
}

/** À appeler dans une page pour ajouter un dernier niveau de fil d'Ariane (ex. code). */
export function useSetBreadcrumb(label: string | null) {
  const { setExtra } = useBreadcrumb();
  useEffect(() => {
    setExtra(label);
    return () => setExtra(null);
  }, [label, setExtra]);
}
