import Icon from "./Icon";

export default function EmptyState({ icon = "search", message }: { icon?: string; message: string }) {
  return (
    <div className="empty-state">
      <div><Icon name={icon} /></div>
      <div>{message}</div>
    </div>
  );
}
