import { useState } from "react";
import type { TreeNode } from "@/App";

type Props = {
  tree: TreeNode;
};

const TYPE_COLOR: Record<string, string> = {
  root: "#94a3b8",
  navbar: "#60a5fa",
  sidebar: "#a78bfa",
  layout: "#94a3b8",
  main: "#94a3b8",
  row: "#94a3b8",
  heading: "#f59e0b",
  paragraph: "#e2e8f0",
  button: "#34d399",
  input: "#38bdf8",
  form: "#fb923c",
  card: "#f472b6",
  table: "#4ade80",
  image: "#fbbf24",
};

function Node({ node, depth = 0 }: { node: TreeNode; depth?: number }) {
  const [open, setOpen] = useState(depth < 3);
  const hasChildren = node.children && node.children.length > 0;
  const color = TYPE_COLOR[node.type] ?? "#94a3b8";

  return (
    <div className="tree-node" style={{ paddingLeft: depth * 18 }}>
      <div
        className="tree-row"
        onClick={() => hasChildren && setOpen(!open)}
        style={{ cursor: hasChildren ? "pointer" : "default" }}
      >
        <span className="tree-toggle">
          {hasChildren ? (open ? "▾" : "▸") : "·"}
        </span>
        <span className="tree-type" style={{ color }}>
          {node.type}
        </span>
        {node.text && (
          <span className="tree-text">"{node.text.slice(0, 40)}{node.text.length > 40 ? "…" : ""}"</span>
        )}
        {node.confidence !== undefined && node.confidence > 0 && (
          <span className="tree-conf">{Math.round(node.confidence * 100)}%</span>
        )}
        <span className="tree-geo">
          {node.w}×{node.h} @({node.x},{node.y})
        </span>
      </div>
      {open && hasChildren && (
        <div className="tree-children">
          {node.children.map((child, i) => (
            <Node key={i} node={child} depth={depth + 1} />
          ))}
        </div>
      )}
    </div>
  );
}

export function TreeViewer({ tree }: Props) {
  if (!tree) return <div className="code-empty">No tree data.</div>;
  return (
    <div className="tree-viewer">
      <p className="tree-hint">Click to expand/collapse nodes · Colors indicate element type</p>
      <div className="tree-body">
        <Node node={tree} depth={0} />
      </div>
    </div>
  );
}
