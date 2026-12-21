"""
=============================================================================
INTERVIEW PROBLEM 16: Policy Premium Rating Engine
Difficulty: Senior Software Engineer | Estimated time: 45 min
=============================================================================

CONTEXT
-------
You're building the premium rating engine for a management and professional
liability insurance platform. Brokers submit applications on behalf of their
clients; underwriters use your engine to calculate base premiums, apply risk
modifiers, and analyze portfolio exposure.

For this problem you are building a PremiumRatingEngine class.
Store all state in instance variables initialized in `__init__`.
Class-level variables will bleed between tests and between instances — avoid them.
You choose the internal data structures; the public interface is what matters.

DATA MODEL
----------
PolicySubmission:
  {
    "submission_id":    str,
    "coverage_type":    str,       # "epl" | "do" | "fiduciary"
    "company_name":     str,
    "employee_count":   int,
    "annual_revenue":   int,       # dollars
    "years_in_business": int,
    "industry_risk":    str,       # "low" | "medium" | "high"
    "requested_limit":  int,       # policy limit in dollars
    "deductible":       int,       # self-insured retention in dollars
    "prior_claims":     list,      # list of PriorClaim dicts (see below)
  }

PriorClaim:
  {
    "year":        int,    # calendar year of the claim
    "amount":      int,    # dollars paid/reserved
    "claim_type":  str,    # e.g. "epl", "do", "fiduciary"
  }

PREMIUM RATING RULES
--------------------
Base premium by coverage type (Part 1):
  EPL:       $1,200 + ($15 × employee_count) + (annual_revenue × 0.0008)
  D&O:       $2,500 + (annual_revenue × 0.0010)
  Fiduciary: $800   + (annual_revenue × 0.0004)
  Cap:       base_premium may not exceed 3% of requested_limit
  Floor:     base_premium may not be less than $500

Risk modifiers applied to base premium (Part 2):
  industry_risk:
    "low"    → × 0.85
    "medium" → × 1.00
    "high"   → × 1.35
  years_in_business:
    < 3      → × 1.25
    3–10     → × 1.00
    > 10     → × 0.90
  prior_claims in the last 3 years (relative to the current_year argument):
    Each qualifying claim adds +15% (multiplicative modifier cap: +60%)
    Qualifying = claim_type matches coverage_type OR claim_type is "any"

  Final premium = base × industry_modifier × tenure_modifier × claims_modifier
  Final premium floor: max(final, deductible // 10, 500)

# Example
# engine = PremiumRatingEngine()
# engine.add_submission(
#     "sub-001", "epl", "Acme Corp",
#     employee_count=50, annual_revenue=5_000_000,
#     years_in_business=7, industry_risk="medium",
#     requested_limit=1_000_000, deductible=10_000,
# )
# engine.calculate_base_premium("sub-001")
# -> 1200 + (15 * 50) + (5_000_000 * 0.0008) = 1200 + 750 + 4000 = 5950
# engine.record_prior_claim("sub-001", year=2023, amount=50000, claim_type="epl")
# engine.calculate_final_premium("sub-001", current_year=2025)
# -> base=5950, industry=×1.0, tenure=×1.0, claims=×1.15 → final=6842 (rounded)

=============================================================================
PART 1 — Submission management and base premium calculation
=============================================================================

Implement `add_submission`, `get_submission`, and `calculate_base_premium`.

"""

from __future__ import annotations

COVERAGE_TYPES = {"epl", "do", "fiduciary"}
INDUSTRY_RISKS = {"low", "medium", "high"}


class PremiumRatingEngine:
    """
    Calculates premiums for management and professional liability submissions.
    """

    def __init__(self):
        self.policy_submissions = {}

    # ── Part 1 ────────────────────────────────────────────────────────────────

    def add_submission(
        self,
        submission_id: str,
        coverage_type: str,
        company_name: str,
        employee_count: int,
        annual_revenue: int,
        years_in_business: int,
        industry_risk: str,
        requested_limit: int,
        deductible: int,
    ) -> dict:
        """
        Register a new policy submission.

        Parameters
        ----------
        submission_id : str
            Unique identifier for the submission.
        coverage_type : str
            One of "epl", "do", or "fiduciary".
        company_name : str
        employee_count : int
        annual_revenue : int
            Annual revenue in dollars.
        years_in_business : int
        industry_risk : str
            One of "low", "medium", or "high".
        requested_limit : int
            Requested policy limit in dollars.
        deductible : int
            Self-insured retention in dollars.

        Returns
        -------
        dict
            The stored submission dict (prior_claims starts as empty list).

        Raises
        ------
        ValueError
            If submission_id already exists, coverage_type is not one of
            "epl"/"do"/"fiduciary", or industry_risk is not one of
            "low"/"medium"/"high".
        """
        if self.policy_submissions.get(submission_id):
            raise ValueError('submission already exists')
        if coverage_type not in COVERAGE_TYPES:
            raise ValueError('coverage type not in epl/do/fiduciary')
        if industry_risk not in INDUSTRY_RISKS:
            raise ValueError('industry risk not in low/medium/high')
        submission = {
            "submission_id": submission_id,
            "coverage_type": coverage_type,
            "company_name": company_name,
            "employee_count": employee_count,
            "annual_revenue": annual_revenue,
            "years_in_business": years_in_business,
            "industry_risk": industry_risk,
            "requested_limit": requested_limit,
            "deductible": deductible,
            "prior_claims": []
        }
        self.policy_submissions[submission_id] = submission
        return submission

    def get_submission(self, submission_id: str) -> dict:
        """
        Return the submission dict.

        Raises
        ------
        KeyError
            If submission_id does not exist.
        """
        submission = self.policy_submissions.get(submission_id)
        if submission is None:
            raise KeyError('submission does not exist')
        return submission

    def calculate_base_premium(self, submission_id: str) -> int:
        """
        Calculate and return the base premium (integer, dollars) using the
        PREMIUM RATING RULES defined in the module docstring.

        Apply the cap (3% of requested_limit) and floor ($500) after computing
        the type-specific formula.

        Does NOT persist the result — call this as many times as you like.

        Raises
        ------
        KeyError
            If submission_id does not exist.
        """
        submission = self.policy_submissions.get(submission_id)
        if submission is None:
            raise KeyError('submission does not exist')
        if submission["coverage_type"] == "epl":
            base_premium = 1200 + (15 * submission["employee_count"]) + (submission["annual_revenue"] * 0.0008)
        if submission["coverage_type"] == "do":
            base_premium = 2500 + (submission["annual_revenue"] * 0.0010)
        if submission["coverage_type"] == "fiduciary":
            base_premium = 800 + (submission["annual_revenue"] * 0.0004)

        cap = submission["requested_limit"] * 0.03
        floor = 500
        if cap < floor:
            return floor
        if base_premium > cap:
            return cap
        return base_premium

    # ── Part 2 ────────────────────────────────────────────────────────────────

    def record_prior_claim(
        self,
        submission_id: str,
        year: int,
        amount: int,
        claim_type: str,
    ) -> dict:
        """
        Append a PriorClaim to the submission's prior_claims list.

        Parameters
        ----------
        submission_id : str
        year : int
            Calendar year of the claim.
        amount : int
            Dollars paid or reserved.
        claim_type : str
            The coverage line the claim was made under (e.g. "epl", "do",
            "fiduciary"). Use "any" to match all coverage types.

        Returns
        -------
        dict
            The updated submission dict.

        Raises
        ------
        KeyError
            If submission_id does not exist.
        """
        submission = self.policy_submissions.get(submission_id)
        if submission is None:
            raise KeyError('submission does not exist')
        submission["prior_claims"].append({
            "year": year,
            "amount": amount,
            "claim_type": claim_type
        })
        return submission

    def calculate_final_premium(
        self,
        submission_id: str,
        current_year: int,
    ) -> dict:
        """
        Apply risk modifiers to the base premium and return a breakdown.

        Calls `calculate_base_premium` internally — do not duplicate its logic.

        A "qualifying" prior claim is one whose claim_type matches the
        submission's coverage_type OR whose claim_type is "any", AND whose
        year is within the last 3 years (i.e. year >= current_year - 2).

        Each qualifying claim adds ×1.15 to the claims modifier, capped at
        ×1.60 total (i.e. max 4 qualifying claims make a difference).

        Final premium floor: max(computed_final, deductible // 10, 500).
        Round to the nearest dollar (int).

        Parameters
        ----------
        submission_id : str
        current_year : int
            Reference year for evaluating "last 3 years" of prior claims.

        Returns
        -------
        dict
            {
              "base_premium":        int,
              "industry_modifier":   float,
              "tenure_modifier":     float,
              "claims_modifier":     float,
              "final_premium":       int,
            }

        Raises
        ------
        KeyError
            If submission_id does not exist.
        """
        submission = self.policy_submissions.get(submission_id)
        if submission is None:
            raise KeyError('submission does not exist')

        # calculate tenure modifier
        if submission["years_in_business"] < 3:
            tenure_modifier = 1.25
        elif 3 <= submission["years_in_business"] <= 10:
            tenure_modifier = 1.00
        elif submission["years_in_business"] > 10:
            tenure_modifier = 0.9

        # calculate industry modifier
        if submission["industry_risk"] == "low":
            industry_modifier = 0.85
        elif submission["industry_risk"] == "medium":
            industry_modifier = 1.00
        elif submission["industry_risk"] == "high":
            industry_modifier = 1.35

        # calculate claims modifier
        claims_modifier = 100
        claims_last_three_years = [claim for claim in submission["prior_claims"] if (current_year - claim["year"]) <= 3]
        for claim in claims_last_three_years:
            if claims_modifier == 160: # hit modifier cap
                break
            if claim["claim_type"] == submission["coverage_type"]:
                claims_modifier += 15
            if claim["claim_type"] == "any":
                claims_modifier += 15

        # calculate final premium floor
        claims_modifier = claims_modifier / 100
        base_premium = self.calculate_base_premium(submission_id)
        computed_final = round(base_premium * industry_modifier * tenure_modifier * claims_modifier)
        final_premium_floor = max(computed_final, submission["deductible"] // 10, 500)

        return {
            "base_premium": base_premium,
            "industry_modifier": industry_modifier,
            "tenure_modifier": tenure_modifier,
            "claims_modifier": claims_modifier,
            "final_premium": final_premium_floor
        }

    # ── Part 3 ────────────────────────────────────────────────────────────────

    def get_submissions_by_coverage_type(self) -> dict[str, list[dict]]:
        """
        Return all submissions grouped by coverage_type.

        Returns
        -------
        dict
            Keys are coverage types that have at least one submission.
            Values are lists of submission dicts, sorted by submission_id.
        """
        submissions_by_coverage_type = {}
        for submission in self.policy_submissions.values():
            coverage_type = submission["coverage_type"]
            if submissions_by_coverage_type.get(coverage_type) is None:
                submissions_by_coverage_type[coverage_type] = [submission]
            else:
                submissions_by_coverage_type[coverage_type].append(submission)
        for coverage_type in submissions_by_coverage_type:
            submissions_by_coverage_type[coverage_type].sort(key=lambda x: x["submission_id"])
        return submissions_by_coverage_type

    def get_portfolio_metrics(self, current_year: int) -> dict:
        """
        Aggregate statistics across all submissions.

        Calls `calculate_final_premium` for each submission — do not duplicate
        its logic.

        Returns
        -------
        dict
            {
              "total_submissions":  int,
              "total_premium":      int,   # sum of all final premiums
              "average_premium":    int,   # rounded to nearest dollar
              "by_coverage_type":   {
                  coverage_type: {
                      "count":           int,
                      "total_premium":   int,
                  },
                  ...                      # only types with submissions
              },
            }
        """
        epl_count = 0
        do_count = 0
        fiduciary_count = 0
        epl_total_premium = 0
        do_total_premium = 0
        fiduciary_total_premium = 0
        total_premium = 0

        for submission in self.policy_submissions.values():
            final_premium = self.calculate_final_premium(submission["submission_id"], current_year)["final_premium"]
            total_premium += final_premium
            if submission["coverage_type"] == "epl":
                epl_count += 1
                epl_total_premium += final_premium
            elif submission["coverage_type"] == "do":
                do_count += 1
                do_total_premium += final_premium
            elif submission["coverage_type"] == "fiduciary":
                fiduciary_count += 1
                fiduciary_total_premium += final_premium

        total_submissions = len(self.policy_submissions.values())
        average_premium = round(total_premium / total_submissions) if total_submissions else 0
        if total_submissions == 0:
            by_coverage_type = {}
        else:
            by_coverage_type = {
                "epl": {
                    "count": epl_count,
                    "total_premium": epl_total_premium
                },
                "do": {
                    "count": do_count,
                    "total_premium": do_total_premium
                },
                "fiduciary": {
                    "count": fiduciary_count,
                    "total_premium": fiduciary_total_premium
                }
            }
        return {
            "total_submissions": total_submissions,
            "total_premium": total_premium,
            "average_premium": average_premium,
            "by_coverage_type": by_coverage_type
        }

    def get_high_risk_submissions(
        self,
        current_year: int,
        modifier_threshold: float,
    ) -> list[dict]:
        """
        Return submissions whose effective overall modifier exceeds the
        threshold.

        Effective modifier = final_premium / base_premium.

        Calls `calculate_final_premium` internally.

        Parameters
        ----------
        current_year : int
        modifier_threshold : float
            E.g. 1.30 — return submissions with a modifier > 1.30.

        Returns
        -------
        list[dict]
            Each item:
            {
              "submission_id":    str,
              "company_name":     str,
              "coverage_type":    str,
              "effective_modifier": float,  # rounded to 4 decimal places
              "final_premium":    int,
            }
            Sorted by effective_modifier descending, then submission_id ascending.
        """
        high_risk_submissions = []
        for submission in self.policy_submissions.values():
            calculated_final_premium = self.calculate_final_premium(submission["submission_id"], current_year)
            base_premium = calculated_final_premium["base_premium"]
            final_premium = calculated_final_premium["final_premium"]
            effective_modifier = final_premium / base_premium
            if effective_modifier > modifier_threshold:
                high_risk_submissions.append({
                    "submission_id": submission["submission_id"],
                    "company_name": submission["company_name"],
                    "coverage_type": submission["coverage_type"],
                    "effective_modifier" : round(effective_modifier, 4),
                    'final_premium': final_premium
                })
        return sorted(high_risk_submissions, key=lambda x: (-x["effective_modifier"], x["submission_id"]))