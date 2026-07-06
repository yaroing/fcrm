import { useEffect, useState, type FormEvent } from "react";
import { useTranslation } from "react-i18next";
import { useToast } from "@/hooks/useToast";
import Icon from "./Icon";

export interface Field {
  name: string;
  label: string;
  type?: "text" | "number" | "checkbox" | "select";
  options?: { value: string; label: string }[];
  required?: boolean;
  hideInTable?: boolean;
}

interface CrudApi<T> {
  list: () => Promise<T[]>;
  create: (payload: Partial<T>) => Promise<T>;
  remove: (id: string) => Promise<void>;
}

export default function CrudTable<T extends { id: string }>({
  title,
  api,
  fields,
}: {
  title: string;
  api: CrudApi<T>;
  fields: Field[];
}) {
  const { t } = useTranslation();
  const { toast } = useToast();
  const [rows, setRows] = useState<T[]>([]);
  const [form, setForm] = useState<Record<string, unknown>>({});
  const [showForm, setShowForm] = useState(false);

  async function reload() {
    setRows(await api.list());
  }
  useEffect(() => {
    reload().catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function onCreate(e: FormEvent) {
    e.preventDefault();
    try {
      await api.create(form as Partial<T>);
      setForm({});
      setShowForm(false);
      await reload();
      toast(t("config.created"), "success");
    } catch {
      toast(t("config.error"), "error");
    }
  }

  async function onDelete(id: string) {
    try {
      await api.remove(id);
      await reload();
      toast(t("config.deleted"), "success");
    } catch {
      toast(t("config.error"), "error");
    }
  }

  const tableFields = fields.filter((f) => !f.hideInTable);

  return (
    <div className="stack">
      <div className="page-head">
        <h1>{title}</h1>
        <button className="btn" onClick={() => setShowForm((v) => !v)}>
          <Icon name="plus" /> {t("config.add")}
        </button>
      </div>

      <div className="card">
      {showForm && (
      <form onSubmit={onCreate} className="add-panel row" style={{ alignItems: "flex-end" }}>
        {fields.map((f) => (
          <div key={f.name} className="field" style={{ margin: 0 }}>
            <label style={{ fontSize: "0.8rem" }}>{f.label}</label>
            {f.type === "select" ? (
              <select
                value={(form[f.name] as string) ?? ""}
                onChange={(e) => setForm({ ...form, [f.name]: e.target.value })}
              >
                <option value="">—</option>
                {f.options?.map((o) => (
                  <option key={o.value} value={o.value}>{o.label}</option>
                ))}
              </select>
            ) : f.type === "checkbox" ? (
              <input
                type="checkbox"
                checked={Boolean(form[f.name])}
                onChange={(e) => setForm({ ...form, [f.name]: e.target.checked })}
              />
            ) : (
              <input
                type={f.type === "number" ? "number" : "text"}
                value={(form[f.name] as string) ?? ""}
                required={f.required}
                onChange={(e) =>
                  setForm({
                    ...form,
                    [f.name]: f.type === "number" ? Number(e.target.value) : e.target.value,
                  })
                }
              />
            )}
          </div>
        ))}
        <button className="btn" type="submit"><Icon name="check" /> {t("config.save")}</button>
        <button className="btn btn--ghost" type="button" onClick={() => setShowForm(false)}>{t("config.cancel")}</button>
      </form>
      )}

      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr>
              {tableFields.map((f) => <th key={f.name}>{f.label}</th>)}
              <th>{t("config.actions")}</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.id}>
                {tableFields.map((f) => {
                  const val = (row as Record<string, unknown>)[f.name];
                  return <td key={f.name}>{typeof val === "boolean" ? (val ? "✓" : "—") : String(val ?? "")}</td>;
                })}
                <td>
                  <button className="btn btn--danger btn--sm" onClick={() => onDelete(row.id)}>
                    <Icon name="trash" size={14} /> {t("config.delete")}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      </div>
    </div>
  );
}
