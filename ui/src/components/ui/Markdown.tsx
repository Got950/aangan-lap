import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

/** Renders repo markdown (RETROSPECTIVE, PLAN, STATUS). Raw HTML is not rendered (react-markdown default). */
export function Markdown({ source }: { source: string }) {
  return (
    <div className="vc-prose">
      <ReactMarkdown remarkPlugins={[remarkGfm]}>{source}</ReactMarkdown>
    </div>
  );
}
