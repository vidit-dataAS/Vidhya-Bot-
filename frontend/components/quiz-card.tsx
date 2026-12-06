"use client";

import * as React from "react";
import { CheckCircle2, XCircle } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { cn } from "@/lib/utils";

interface Question {
  question: string;
  options: string[];
  answer_index: number;
  explanation?: string;
}

export function QuizCard({ quiz }: { quiz: any }) {
  const questions: Question[] = quiz?.questions ?? [];
  const [answers, setAnswers] = React.useState<Record<number, number>>({});
  if (!questions.length) return null;

  return (
    <Card className="mt-3">
      <CardHeader>
        <CardTitle>{quiz.title ?? "Quiz"}</CardTitle>
      </CardHeader>
      <CardContent className="space-y-5">
        {questions.map((q, qi) => {
          const picked = answers[qi];
          const answered = picked !== undefined;
          return (
            <div key={qi}>
              <p className="mb-2 font-medium">
                {qi + 1}. {q.question}
              </p>
              <div className="grid gap-2">
                {q.options.map((opt, oi) => {
                  const isCorrect = oi === q.answer_index;
                  const isPicked = picked === oi;
                  return (
                    <button
                      key={oi}
                      disabled={answered}
                      onClick={() => setAnswers((a) => ({ ...a, [qi]: oi }))}
                      className={cn(
                        "flex cursor-pointer items-center justify-between rounded-md border border-border px-3 py-2 text-left text-sm transition-colors duration-150",
                        !answered && "hover:bg-accent",
                        answered && isCorrect && "border-green-500/50 bg-green-500/10",
                        answered && isPicked && !isCorrect && "border-red-500/50 bg-red-500/10"
                      )}
                    >
                      <span>{opt}</span>
                      {answered && isCorrect && <CheckCircle2 className="h-4 w-4 text-green-600" />}
                      {answered && isPicked && !isCorrect && <XCircle className="h-4 w-4 text-red-600" />}
                    </button>
                  );
                })}
              </div>
              {answered && q.explanation && (
                <p className="mt-2 text-sm text-muted-foreground">💡 {q.explanation}</p>
              )}
            </div>
          );
        })}
      </CardContent>
    </Card>
  );
}
