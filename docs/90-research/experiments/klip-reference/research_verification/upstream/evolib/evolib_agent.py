import math
import random
import re
from collections import Counter

import numpy as np

from utils import (
    extract_fenced_blocks,
    extract_first_fenced_block,
    extract_if_condition,
)


class EvoLibAgent:
    """Core EvoLib workflow with benchmark-specific iteration logic."""

    def __init__(
        self,
        llm,
        embedder,
        eval_function,
        solver_prompt,
        insight_generation_prompt,
        skill_consolidation_prompt,
        insight_consolidation_prompt,
        solution_extractor,
        skill_extractor,
        solution_comparison_prompt=None,
        k_q_per_problem=3,
        k_sample_skills=10,
        k_sample_insights=10,
        w_IG=1.0,
        consolidation_similarity_threshold=0.8,
        IG_update_rate=0.5,
        eps=0.01,
    ):
        self.llm = llm
        self.embedder = embedder
        self.eval_function = eval_function
        self.solver_prompt = solver_prompt
        self.insight_generation_prompt = insight_generation_prompt
        self.skill_consolidation_prompt = skill_consolidation_prompt
        self.insight_consolidation_prompt = insight_consolidation_prompt
        self.solution_extractor = solution_extractor
        self.skill_extractor = skill_extractor
        self.solution_comparison_prompt = solution_comparison_prompt
        self.k_q_per_problem = k_q_per_problem
        self.k_sample_skills = k_sample_skills
        self.k_sample_insights = k_sample_insights
        self.w_IG = w_IG
        self.consolidation_similarity_threshold = consolidation_similarity_threshold
        self.IG_update_rate = IG_update_rate
        self.eps = eps

        self.skill_lib = {}
        self.insight_lib = {}

    def setup_state(self):
        self.skill_lib = {}
        self.insight_lib = {}

    def load_state(self, skill_lib, insight_lib):
        self.skill_lib = skill_lib
        self.insight_lib = insight_lib

    def get_state(self):
        return {
            "skill_lib": self.skill_lib,
            "insight_lib": self.insight_lib,
        }

    def _sample_from_library(self):
        sample_skills = []
        sample_insights = []
        p_choice = random.random()

        if self.skill_lib and p_choice < 0.4:
            skills, weights = [], []
            for skill, value in self.skill_lib.items():
                skills.append(skill)
                weight = self.w_IG * max(value[0], self.eps)
                if self.w_IG < 100:
                    # Match legacy defaults as closely as possible.
                    weight += np.mean(value[1]) if value[1] else 0.5
                weights.append(weight)
            sample_skills = random.choices(
                skills,
                weights=weights,
                k=min(len(skills), self.k_sample_skills),
            )
        elif self.insight_lib and p_choice < 0.7:
            insights, weights = [], []
            for insight, value in self.insight_lib.items():
                insights.append(insight)
                weight = max(np.mean(value[0]) if value[0] else 0.5, self.eps)
                weights.append(weight)
            sample_insights = (
                random.choices(
                    insights,
                    weights=weights,
                    k=min(len(insights), self.k_sample_insights),
                )
                if insights
                else []
            )
        return sample_skills, sample_insights

    def generate_insight(self, problem_desc, solution, test_result=None):
        prompt = self.insight_generation_prompt(problem_desc, solution, test_result)
        response = self.llm.generate(prompt, temperature=0, top_p=0.5)[0]

        insight = extract_first_fenced_block(response, "insight")
        if not insight:
            match = re.search(r"<insight>(?s:.*?)</insight>", response)
            if match is not None:
                insight = match.group(0).replace("<insight>", "").replace("</insight>", "").strip()
        if insight == "N/A":
            return ""
        return insight

    def consolidate_skills(self, skills):
        prompt = self.skill_consolidation_prompt(skills)
        response = self.llm.generate(prompt, temperature=0, top_p=0.5)[0]
        return self.skill_extractor(response)

    def consolidate_insights(self, insights):
        prompt = self.insight_consolidation_prompt(insights)
        response = self.llm.generate(prompt, temperature=0, top_p=0.5)[0]
        consolidated_insights = extract_fenced_blocks(response, "insights")

        return [
            insight.strip()
            for insight in consolidated_insights.split("\n")
            if insight.strip().startswith("If ")
        ]

    def is_better_solution(self, problem, solution_1, solution_2):
        prompt = self.solution_comparison_prompt(problem, solution_1, solution_2)
        response = self.llm.generate(prompt, temperature=0, top_p=0.5)[0]
        judgment = extract_first_fenced_block(response, "judgment")
        return "solution 2" in judgment.lower()

    def add_new_insight(self, new_insight):
        if not new_insight:
            return

        new_embedding = self.embedder.embed_strings([extract_if_condition(new_insight)])[0]
        similar_insights = []
        for insight, value in self.insight_lib.items():
            embedding = value[-1]
            similarity = self.embedder.embedding_similarity(new_embedding, embedding)
            if similarity > self.consolidation_similarity_threshold:
                similar_insights.append((insight, similarity))

        if len(similar_insights) == 0:
            self.insight_lib[new_insight] = [[], new_embedding]
            return

        similar_insights = sorted(similar_insights, key=lambda x: x[1], reverse=True)
        similar_insight_codes = [insight for insight, _ in similar_insights]
        old_insight = similar_insight_codes[0]
        consolidated_insights = self.consolidate_insights([old_insight, new_insight])

        if len(consolidated_insights) == 1:
            new_future_IG = self.insight_lib[old_insight][0]
            del self.insight_lib[old_insight]
        else:
            new_future_IG = []

        for insight in consolidated_insights:
            if insight not in self.insight_lib:
                self.insight_lib[insight] = [
                    new_future_IG,
                    self.embedder.embed_strings([extract_if_condition(insight)])[0],
                ]

    def add_new_skills(self, new_skills, IG_score):
        if not new_skills:
            return

        docstrings = [docstring for _, docstring in new_skills]
        embeddings = self.embedder.embed_strings(docstrings)
        for (new_skill, new_docstring), new_embedding in zip(new_skills, embeddings):
            similar_skills = []
            for skill, value in self.skill_lib.items():
                skill_embedding = value[3]
                similarity = self.embedder.embedding_similarity(new_embedding, skill_embedding)
                if similarity > self.consolidation_similarity_threshold:
                    similar_skills.append((skill, similarity))

            if len(similar_skills) == 0:
                self.skill_lib[new_skill] = [IG_score, [], new_docstring, new_embedding]
                continue

            similar_skills = sorted(similar_skills, key=lambda x: x[1], reverse=True)
            similar_skill_codes = [skill for skill, _ in similar_skills]
            old_skill = similar_skill_codes[0]
            consolidated_skills = self.consolidate_skills([old_skill, new_skill])

            if len(consolidated_skills) == 1:
                old_IG = self.skill_lib[old_skill][0]
                new_IG = self.IG_update_rate * IG_score + (1 - self.IG_update_rate) * old_IG
                new_future_IG = self.skill_lib[old_skill][1]
                del self.skill_lib[old_skill]
            else:
                new_IG = IG_score
                new_future_IG = []

            for skill, docstring in consolidated_skills:
                if skill not in self.skill_lib:
                    self.skill_lib[skill] = [
                        new_IG,
                        new_future_IG,
                        docstring,
                        self.embedder.embed_strings([docstring])[0],
                    ]

    def compute_IG(self, best_score, score_list):
        return math.log(max(best_score, self.eps)) - math.log(max(np.mean(score_list), self.eps))

    def update_future_IG_for_insights(self, best_score, best_sample_insights, score_list, sample_insights_list):
        for insight in best_sample_insights:
            if insight in self.insight_lib:
                future_IG_baselines = []
                for score, insight_list in zip(score_list, sample_insights_list):
                    if insight not in insight_list:
                        future_IG_baselines.append(score)
                if future_IG_baselines:
                    future_IG = math.log(max(best_score, self.eps)) - math.log(
                        max(np.mean(future_IG_baselines), self.eps)
                    )
                    self.insight_lib[insight][0].append(future_IG)

    def update_future_IG_for_skills(self, best_score, best_sample_skills, score_list, sample_skills_list):
        for skill in best_sample_skills:
            if skill in self.skill_lib:
                future_IG_baselines = []
                for score, skill_list in zip(score_list, sample_skills_list):
                    if skill not in skill_list:
                        future_IG_baselines.append(score)
                if future_IG_baselines:
                    future_IG = math.log(max(best_score, self.eps)) - math.log(
                        max(np.mean(future_IG_baselines), self.eps)
                    )
                    self.skill_lib[skill][1].append(future_IG)

    def run_iteration(
        self,
        problem,
        syn_eval_target,
        true_eval_target,
        prev_best_score=0,
        prev_best_solution="",
        solution_prefix_string="",
    ):
        """Run a single EvoLib iteration on a problem.

        Args:
            problem: problem description string.
            syn_eval_target: target passed to ``eval_function`` for per-sample synthetic
                scoring. If ``None``, falls back to majority-vote scoring.
            true_eval_target: target passed to ``eval_function`` for the final evaluation.
            prev_best_score: caller's current best score for this problem.
            prev_best_solution: caller's current best solution for this problem.
            solution_prefix_string: optional string prepended to the solution before
                evaluation (used by tasks like BigCodeBench that need shared imports).

        Returns a dict with:
        best_score: best estimated score between 0 and 1
        best_solution: the best solution found during this iteration
        best_skills: the skills extracted from the best solution
        best_insights: the insights extracted from the best solution
        is_improving: whether the best solution is an improvement over the previous best based on the score estimation
        IG_score: the information gain score of the best solution
        eval_score: (true) evaluation score between 0 and 1
        """
        score_list = []
        test_result_list = []
        answer_list = []
        new_skills_list = []
        sample_skills_list = []
        sample_insights_list = []
        solution_list = []

        for _ in range(self.k_q_per_problem):
            sample_skills, sample_insights = self._sample_from_library()

            prompt = self.solver_prompt(problem, sample_skills, sample_insights)
            return_text = self.llm.generate(prompt, temperature=0, top_p=0.5)[0]

            prefix = solution_prefix_string + "\n" + "\n".join(sample_skills)
            solution = self.solution_extractor(return_text, prefix)
            new_skills = self.skill_extractor(return_text)

            if syn_eval_target is None:
                try:
                    answer = (
                        re.findall(r"<answer>(?s:.*?)</answer>", return_text)[0]
                        .replace("<answer>", "")
                        .replace("</answer>", "")
                        .replace("$", "")
                        .strip()
                    )
                except Exception:
                    answer = None
                answer_list.append(answer)
                test_result_list.append(None)
            else:
                score, test_result = self.eval_function(solution, syn_eval_target)
                score_list.append(score)
                test_result_list.append(test_result)

            new_skills_list.append(new_skills)
            sample_skills_list.append(sample_skills)
            sample_insights_list.append(sample_insights)
            solution_list.append(solution)

        # Use majority vote if no synthetic evaluation target is provided
        if syn_eval_target is None:
            answer_counts = Counter(ans for ans in answer_list if ans)
            majority_answer = answer_counts.most_common(1)[0][0] if answer_counts else None
            score_list = [
                1.0 if majority_answer and ans == majority_answer else 0.0
                for ans in answer_list
            ]

        if not score_list:
            return None

        # Find the best solution
        best_score = -1
        best_solution = ""
        best_test_result = {}
        best_new_skills = []
        best_sample_skills = []
        best_sample_insights = []
        for score, new_skills, sample_skills, sample_insights, solution, test_result in zip(
            score_list,
            new_skills_list,
            sample_skills_list,
            sample_insights_list,
            solution_list,
            test_result_list,
        ):
            if score > best_score:
                best_score = score
                best_solution = solution
                best_test_result = test_result if test_result is not None else {}
                best_new_skills = new_skills
                best_sample_skills = sample_skills
                best_sample_insights = sample_insights

        # Compute IG score for the best solution
        IG_score = self.compute_IG(best_score, score_list)

        # Add new insights into the library
        new_insight = None
        if best_test_result:
            if best_score < 1:
                new_insight = self.generate_insight(problem, best_solution, best_test_result)
                self.add_new_insight(new_insight)
        else:
            if best_solution:
                new_insight = self.generate_insight(problem, best_solution, None)
                if new_insight:
                    self.add_new_insight(new_insight)
                    best_score = best_score * 0.5
                    score_list = [score * 0.5 for score in score_list]

        # Add new skills into the library only if the best solution is improving over the previous best
        is_improving = not prev_best_solution or best_score > prev_best_score
        if (
            not is_improving
            and syn_eval_target is None
            and majority_answer
            and self.solution_comparison_prompt is not None
            and self.eval_function(prev_best_solution, majority_answer)[0] == 0
        ):
            if self.is_better_solution(problem, prev_best_solution, best_solution):
                is_improving = True

        if is_improving:
            self.add_new_skills(best_new_skills, IG_score)

        # Update evaluation score
        if is_improving and true_eval_target is not None:
            eval_score, _ = self.eval_function(best_solution, true_eval_target)
        else:
            eval_score = None

        # Update Future IG
        self.update_future_IG_for_insights(
            best_score, best_sample_insights, score_list, sample_insights_list
        )
        self.update_future_IG_for_skills(
            best_score, best_sample_skills, score_list, sample_skills_list
        )

        best_new_skills = [skill for skill, _ in best_new_skills]
        return {
            "best_score": best_score,
            "best_solution": best_solution,
            "best_skills": best_new_skills,
            "best_insights": [new_insight] if new_insight else [],
            "is_improving": is_improving,
            "IG_score": IG_score,
            "eval_score": eval_score,
        }
