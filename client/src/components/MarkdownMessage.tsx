import type { ComponentPropsWithoutRef, ReactNode } from "react";
import ReactMarkdown from "react-markdown";
import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { oneDark, oneLight } from "react-syntax-highlighter/dist/esm/styles/prism";
import remarkGfm from "remark-gfm";
import { useResolvedTheme } from "../lib/useResolvedTheme";

type CodeProps = ComponentPropsWithoutRef<"code"> & {
  inline?: boolean;
  className?: string;
  children?: ReactNode;
};

function CodeBlock({ inline, className, children, ...props }: CodeProps) {
  const resolvedTheme = useResolvedTheme();
  const prismStyle = resolvedTheme === "dark" ? oneDark : oneLight;
  const text = String(children ?? "").replace(/\n$/, "");
  const match = /language-(\w+)/.exec(className ?? "");
  if (!inline && match) {
    return (
      <SyntaxHighlighter style={prismStyle} language={match[1]} PreTag="div">
        {text}
      </SyntaxHighlighter>
    );
  }
  return (
    <code className={className} {...props}>
      {children}
    </code>
  );
}

export function MarkdownMessage({ content }: { content: string }) {
  return (
    <div className="md">
      <ReactMarkdown remarkPlugins={[remarkGfm]} components={{ code: CodeBlock }}>
        {content}
      </ReactMarkdown>
    </div>
  );
}
