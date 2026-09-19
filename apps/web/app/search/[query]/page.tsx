import { redirect } from "next/navigation";

export default function QueryPage({ params }: { params: { query: string } }) {
  redirect(`/search?q=${encodeURIComponent(decodeURIComponent(params.query))}&mode=text`);
}
