"use client";

import React, { useEffect, useState } from "react";
import { MessageSquarePlus, Send, Sparkles, Target, Trash2 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { Alert, Badge, Button, Card, Input, Skeleton } from "@/components/ui/primitives";
import { apiFetch, ApiError } from "@/lib/api";
import type { ChatConversation } from "@/lib/types";

const SUGGESTED_QUESTIONS = [
  "Which career paths fit my verified academic profile best?",
  "What should I learn next after HSC?",
  "Which missing skills should I prioritize this month?",
  "What practical projects should I build for my portfolio?",
  "What should I focus on this week?",
];

export default function CopilotPage() {
  const [conversations, setConversations] = useState<ChatConversation[]>([]);
  const [activeConv, setActiveConv] = useState<ChatConversation | null>(null);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const loadConversations = async () => {
    try {
      const list = await apiFetch<ChatConversation[]>("/chat/conversations");
      setConversations(list);
      if (list.length > 0 && !activeConv) {
        setActiveConv(list[0]);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadConversations();
  }, []);

  const sendMessage = async (textToSend?: string) => {
    const content = (textToSend ?? message).trim();
    if (!content) return;
    setSending(true);
    setError(null);
    setNotice(null);
    try {
      const updated = await apiFetch<ChatConversation>("/chat/send", {
        method: "POST",
        body: JSON.stringify({
          conversation_id: activeConv?.id || null,
          message: content,
        }),
      });
      setMessage("");
      setActiveConv(updated);
      setConversations((prev) => {
        const others = prev.filter((c) => c.id !== updated.id);
        return [updated, ...others];
      });
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not send message.");
    } finally {
      setSending(false);
    }
  };

  const applySuggestedGoal = async (careerTitle: string) => {
    await apiFetch("/profile", {
      method: "PUT",
      body: JSON.stringify({ target_career_title: careerTitle }),
    });
    setNotice(`Target career goal updated to "${careerTitle}".`);
  };

  const deleteConv = async (id: string) => {
    await apiFetch(`/chat/conversations/${id}`, { method: "DELETE" });
    setConversations((prev) => prev.filter((c) => c.id !== id));
    if (activeConv?.id === id) setActiveConv(null);
  };

  return (
    <AppShell
      title="AI Career Copilot"
      subtitle="Ask personalized questions grounded in your verified academic records, skills, and active roadmap."
      actions={
        <Button variant="outline" onClick={() => setActiveConv(null)}>
          <MessageSquarePlus className="h-4 w-4" /> New Conversation
        </Button>
      }
    >
      <div className="space-y-4">
        {error && <Alert tone="error">{error}</Alert>}
        {notice && <Alert tone="success">{notice}</Alert>}

        <div className="grid lg:grid-cols-12 gap-5 items-start">
          {/* Conversation History */}
          <Card className="lg:col-span-4 p-4 space-y-3">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">Conversations</p>
            {loading ? (
              <Skeleton className="h-40 w-full" />
            ) : conversations.length === 0 ? (
              <p className="text-xs text-slate-500">No conversations yet. Ask a question to begin.</p>
            ) : (
              <div className="space-y-1.5">
                {conversations.map((c) => (
                  <div
                    key={c.id}
                    onClick={() => setActiveConv(c)}
                    className={`flex items-center justify-between gap-2 rounded-lg p-2.5 text-xs cursor-pointer ${
                      activeConv?.id === c.id ? "bg-teal-50 text-teal-900 font-medium" : "hover:bg-slate-100 text-slate-700"
                    }`}
                  >
                    <span className="truncate">{c.title}</span>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        deleteConv(c.id);
                      }}
                      className="text-slate-400 hover:text-rose-600"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </Card>

          {/* Chat Workspace */}
          <Card className="lg:col-span-8 p-5 flex flex-col min-h-[520px] justify-between space-y-4">
            <div className="space-y-4 overflow-y-auto max-h-[460px] pr-1">
              {!activeConv || activeConv.messages.length === 0 ? (
                <div className="py-8 space-y-5 text-center">
                  <Sparkles className="h-8 w-8 text-teal-700 mx-auto" />
                  <div>
                    <h2 className="text-base font-semibold text-slate-900">Ask your Career Copilot</h2>
                    <p className="text-xs text-slate-500 mt-1">
                      Responses distinguish your verified academic facts from AI recommendations.
                    </p>
                  </div>
                  <div className="flex flex-wrap justify-center gap-2">
                    {SUGGESTED_QUESTIONS.map((q) => (
                      <button
                        key={q}
                        onClick={() => sendMessage(q)}
                        disabled={sending}
                        className="rounded-full border border-slate-200 bg-slate-50 hover:bg-teal-50 hover:border-teal-300 px-3 py-1.5 text-xs text-slate-700 cursor-pointer transition-colors"
                      >
                        {q}
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                activeConv.messages.map((m) => (
                  <div
                    key={m.id}
                    className={`rounded-xl p-4 text-sm ${
                      m.role === "user"
                        ? "bg-teal-700 text-white ml-8"
                        : "bg-slate-50 border border-slate-200 text-slate-800 mr-4 space-y-2.5"
                    }`}
                  >
                    <p className="whitespace-pre-wrap leading-relaxed">{m.content}</p>
                    {m.role === "assistant" && m.structured_metadata?.referenced_facts?.length ? (
                      <div className="flex flex-wrap gap-1.5 pt-2 border-t border-slate-200/70">
                        {m.structured_metadata.referenced_facts.map((fact, idx) => (
                          <Badge key={idx} tone="neutral">Fact: {fact}</Badge>
                        ))}
                      </div>
                    ) : null}
                    {m.role === "assistant" && m.structured_metadata?.suggested_target_career && (
                      <div className="pt-2">
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => applySuggestedGoal(m.structured_metadata.suggested_target_career!)}
                        >
                          <Target className="h-3.5 w-3.5" /> Update Target Career to &ldquo;{m.structured_metadata.suggested_target_career}&rdquo;
                        </Button>
                      </div>
                    )}
                  </div>
                ))
              )}

              {sending && (
                <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 text-xs text-slate-500 animate-pulse">
                  Analyzing your verified profile and preparing guidance...
                </div>
              )}
            </div>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                sendMessage();
              }}
              className="flex gap-2 pt-3 border-t border-slate-200"
            >
              <Input
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                placeholder="Ask about suitable careers, missing skills, weekly study steps..."
                disabled={sending}
              />
              <Button type="submit" disabled={sending || !message.trim()}>
                <Send className="h-4 w-4" />
              </Button>
            </form>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
