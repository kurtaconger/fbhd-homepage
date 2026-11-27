from fbsite import *

# "Can I get an ACA Marketplace plan if my employer offers me coverage?" (written November 27, 2026).
# 2027 affordability percentage 10.22%: IRS Rev. Proc. 2026-26. Minimum value (60%, with substantial hospital and doctor
# coverage): 26 CFR 1.36B-2(c)(3)(vi). Family members tested on the cost of family coverage since 2023 (IRS final rule,
# October 2022). 400% of the federal poverty level for 2027 coverage: 2026 HHS guidelines, $15,960 + $5,680 per person.
# The calculator runs in the reader's browser; nothing is sent anywhere.

PATH = "/questions/employer-coverage-and-marketplace-plans/"
QUESTION = "Can I get an ACA Marketplace plan if my employer offers me coverage?"
TITLE = "Can I Get an ACA Marketplace Plan If My Employer Offers Coverage? The 10.22% and 60% Tests, With a Calculator"
DESC = ("Yes, you can always buy a Marketplace plan. Whether you get a tax credit depends on two tests of your employer's offer: "
        "does it cost you less than 10.22% of household income in 2027, and does it cover at least 60% of costs? Check yours with our calculator.")
CRUMBS = [("/", "Home"), ("/questions/", "Common Questions"), (None, "Employer coverage and Marketplace plans")]
DATE, DATE_H = "2026-11-27", "November 27, 2026"
PCT = 10.22

IRS_RP = "https://www.irs.gov/pub/irs-drop/rp-26-26.pdf"
IRS_FAMILY = "https://www.irs.gov/newsroom/treasury-irs-issue-final-regulations-fixing-family-glitch"
HC_JOB = "https://www.healthcare.gov/have-job-based-coverage/options/"
HC_TOOL = "https://www.healthcare.gov/downloads/employer-coverage-tool.pdf"
HC_HRA = "https://www.healthcare.gov/job-based-help-with-costs/individual-coverage-hras/"
ECFR = "https://www.ecfr.gov/current/title-26/chapter-I/subchapter-A/part-1/subject-group-ECFR4e2e6ef3edee4ea/section-1.36B-2"

FAQ = [
    ("Can I buy a Marketplace plan even if my employer offers coverage?",
     "Yes. A job offer never stops you from buying a Marketplace plan during open enrollment or a special enrollment period. "
     "The employer offer only decides whether you get a premium tax credit and, on Silver plans, lower deductibles and copays."),
    ("What does the checkbox on HealthCare.gov's Browse Plans page do?",
     "When you preview plans, HealthCare.gov asks whether each person is eligible for coverage through a job, Medicare, Medicaid or CHIP. "
     "Checking it for someone removes that person's tax credit from the estimate. Check it for a job offer only if the job plan passes both tests on this page; "
     "if it fails either one, leave it unchecked or the prices you see will be higher than you would pay."),
    ("My employer offers COBRA or retiree coverage. Does that block a tax credit?",
     "Not unless you enroll in it. Being able to sign up for COBRA or a former employer's retiree plan does not affect your tax credit; being enrolled in it does."),
    ("I can join my spouse's plan at work. Does that count?",
     f"Yes. The offer is tested the same way: if the family coverage costs your spouse less than {PCT}% of your household income and meets minimum value, you and the children "
     "cannot get a tax credit. If you are not eligible for your spouse's plan at all, it does not matter."),
    ("My employer gives me an allowance (an HRA) instead of a group plan. What then?",
     f"With an individual coverage HRA (ICHRA), the offer is affordable if the cheapest Silver plan for you alone, minus the monthly allowance, costs less than {PCT}% of your "
     "household income. If it is affordable you use the HRA and get no tax credit; if it is not, you can turn it down and take the credit instead. "
     "A small-employer QSEHRA allowance reduces your tax credit dollar for dollar."),
    ("What if I guess wrong on my application?",
     "Answer the Marketplace application's job-coverage questions with the numbers your employer gives you. If you receive a tax credit you were not eligible for, "
     "you may have to repay it when you file your taxes, and for 2026 coverage on there is no cap on that repayment."),
    ("Does Medicare or Medicaid eligibility work the same way?",
     "If you are eligible for premium-free Medicare Part A, or for NC Medicaid or CHIP, you generally cannot get a Marketplace tax credit. "
     "Unlike job coverage, there is no affordability test."),
]

CALC = f"""<section class="calc" id="calculator" aria-labelledby="calc-title">
<h2 id="calc-title">Calculator: does your employer's offer block a tax credit?</h2>
<p class="calc-intro">Use the numbers from your employer's benefits guide or your HR department. Nothing you type leaves this page.</p>
<form class="calc-form" id="calc-form" novalidate>
<fieldset>
<legend>Your household</legend>
<div class="calc-row">
<label for="c-income">Expected 2027 household income (MAGI)<span class="calc-hint">Everyone on your tax return, before taxes</span></label>
<div class="calc-money"><span>$</span><input id="c-income" type="text" inputmode="decimal" autocomplete="off" placeholder="60,000"></div>
</div>
<div class="calc-row">
<label for="c-size">People on your tax return</label>
<select id="c-size">{"".join(f'<option value="{n}"{" selected" if n == 1 else ""}>{n}</option>' for n in range(1, 9))}</select>
</div>
</fieldset>

<fieldset>
<legend>The 10.22% test: what the employer plan costs you</legend>
<div class="calc-row">
<label for="c-freq">How often is the premium taken from pay?</label>
<select id="c-freq"><option value="12">Monthly</option><option value="26" selected>Every two weeks</option><option value="24">Twice a month</option><option value="52">Weekly</option></select>
</div>
<div class="calc-row">
<label for="c-self">Your cost for the cheapest plan that covers only the employee<span class="calc-hint">Employee-only coverage, per paycheck</span></label>
<div class="calc-money"><span>$</span><input id="c-self" type="text" inputmode="decimal" autocomplete="off" placeholder="95"></div>
</div>
<div class="calc-row">
<label for="c-family">Your cost for the cheapest plan that covers the employee and family<span class="calc-hint">Leave blank if no spouse or children need coverage</span></label>
<div class="calc-money"><span>$</span><input id="c-family" type="text" inputmode="decimal" autocomplete="off" placeholder="420"></div>
</div>
</fieldset>

<fieldset>
<legend>The 60% test: minimum value</legend>
<p class="calc-hint calc-hint-block">The plan's Summary of Benefits and Coverage answers this on its first pages: &ldquo;Does this plan meet the Minimum Value Standards?&rdquo;</p>
<div class="calc-choices" role="radiogroup" aria-label="Does the plan meet minimum value?">
<label><input type="radio" name="c-mv" value="yes" checked> Yes, it meets minimum value</label>
<label><input type="radio" name="c-mv" value="no"> No</label>
<label><input type="radio" name="c-mv" value="unsure"> I&rsquo;m not sure</label>
</div>
<div class="calc-unsure" id="c-unsure" hidden>
<p class="calc-hint calc-hint-block">A rough check from the plan's main features. Only your employer can confirm it.</p>
<div class="calc-choices">
<label><input type="checkbox" id="c-hosp" checked> Covers hospital stays</label>
<label><input type="checkbox" id="c-doc" checked> Covers doctor visits</label>
</div>
<div class="calc-row">
<label for="c-ded">Deductible for one person</label>
<div class="calc-money"><span>$</span><input id="c-ded" type="text" inputmode="decimal" autocomplete="off" placeholder="3,000"></div>
</div>
<div class="calc-row">
<label for="c-oop">Out-of-pocket maximum for one person</label>
<div class="calc-money"><span>$</span><input id="c-oop" type="text" inputmode="decimal" autocomplete="off" placeholder="8,000"></div>
</div>
</div>
</fieldset>
</form>
<div class="calc-result" id="calc-result" aria-live="polite"><p class="calc-wait">Enter your household income and the employee-only cost to see the result.</p></div>
<p class="calc-fine">An estimate for 2027 coverage, not a determination of eligibility. The Marketplace application decides, using what your employer reports.</p>
</section>
<script>
(function () {{
  var PCT = {PCT / 100};
  var FPL = function (n) {{ return 15960 + 5680 * (n - 1); }};
  var $ = function (id) {{ return document.getElementById(id); }};
  var num = function (id) {{ var v = parseFloat(String($(id).value || "").replace(/[$,\\s]/g, "")); return isFinite(v) && v >= 0 ? v : null; }};
  var usd = function (v) {{ return "$" + Math.round(v).toLocaleString("en-US"); }};
  var pct = function (v) {{ return (Math.round(v * 1000) / 10).toFixed(1) + "%"; }};
  function mvStatus() {{
    var pick = (document.querySelector('input[name="c-mv"]:checked') || {{}}).value;
    $("c-unsure").hidden = pick !== "unsure";
    if (pick === "yes") return {{ ok: true, sure: true }};
    if (pick === "no") return {{ ok: false, sure: true }};
    if (!$("c-hosp").checked || !$("c-doc").checked) return {{ ok: false, sure: false, why: "A plan that does not cover both hospital stays and doctor visits does not meet minimum value." }};
    var ded = num("c-ded"), oop = num("c-oop");
    if (ded === null || oop === null) return {{ ok: true, sure: false, why: "Covering hospital stays and doctor visits is the first part of the test. Enter the deductible and out-of-pocket maximum for a rough check of the 60% part." }};
    if (ded <= 7500 && oop <= 12000) return {{ ok: true, sure: false, why: "A plan that covers hospital stays and doctor visits with a deductible and out-of-pocket maximum no higher than a typical 2027 Bronze plan (about $7,500 and $12,000) very likely pays at least 60%." }};
    return {{ ok: true, sure: false, unclear: true, why: "This plan's deductible or out-of-pocket maximum is higher than a typical Bronze plan's, so it may not pay 60% of costs. Ask your employer whether it meets minimum value." }};
  }}
  function verdict(who, yearly, income, mv) {{
    var share = yearly / income, cheap = share <= PCT;
    var line = "<strong>" + who + ":</strong> " + usd(yearly / 12) + " a month is " + pct(share) + " of household income, ";
    line += cheap ? "under the " + (PCT * 100).toFixed(2) + "% limit, so it counts as affordable." : "over the " + (PCT * 100).toFixed(2) + "% limit, so it is not affordable.";
    var blocked = cheap && mv.ok;
    return {{ line: line, blocked: blocked, cheap: cheap }};
  }}
  function run() {{
    var out = $("calc-result"), income = num("c-income"), size = +$("c-size").value, per = +$("c-freq").value;
    var self = num("c-self"), fam = num("c-family"), mv = mvStatus();
    if (!income || self === null) {{ out.innerHTML = '<p class="calc-wait">Enter your household income and the employee-only cost to see the result.</p>'; return; }}
    var html = [], limit = income * PCT / 12;
    html.push('<p class="calc-limit">At ' + usd(income) + ", the employer plan is affordable if it costs you no more than <strong>" + usd(limit) + " a month</strong> (" + usd(limit * 12 / per) + " a paycheck).</p>");
    var e = verdict("Employee-only coverage", self * per, income, mv);
    var f = fam !== null ? verdict("Family coverage", fam * per, income, mv) : null;
    var items = ["<li>" + e.line + "</li>"];
    if (f) items.push("<li>" + f.line + "</li>");
    items.push("<li><strong>Minimum value:</strong> " + (mv.sure ? (mv.ok ? "the plan meets the 60% standard." : "the plan does not meet the 60% standard, so it never blocks a tax credit.") : mv.why) + "</li>");
    html.push('<ul class="calc-lines">' + items.join("") + "</ul>");
    var res = [];
    if (!mv.ok) res.push(["good", "The job offer does not block a tax credit for anyone in your family, because the plan does not meet minimum value."]);
    else {{
      res.push(e.blocked ? ["bad", "The employee can buy a Marketplace plan but gets <strong>no tax credit</strong>: the job plan is affordable" + (mv.sure ? "" : " and probably meets minimum value") + "."]
                         : ["good", "The job plan <strong>does not block a tax credit</strong> for the employee, because employee-only coverage costs more than " + (PCT * 100).toFixed(2) + "% of income."]);
      if (f) res.push(f.blocked ? ["bad", "Your spouse and children get <strong>no tax credit</strong>: family coverage is affordable" + (mv.sure ? "" : " and probably meets minimum value") + "."]
                                : ["good", "The job plan <strong>does not block a tax credit</strong> for your spouse and children, because family coverage costs more than " + (PCT * 100).toFixed(2) + "% of income, even if the employee's own coverage is affordable."]);
      if (mv.unclear) res.push(["warn", "Ask your employer to confirm minimum value; if the plan does not meet it, everyone can get a tax credit."]);
    }}
    var cliff = 4 * FPL(size);
    if (income > cliff) res.push(["warn", "Your income is above 400% of the federal poverty level for " + size + (size === 1 ? " person" : " people") + " (" + usd(cliff) + "), so for 2027 no one in the household gets a tax credit anyway."]);
    else if (income < 1.38 * FPL(size)) res.push(["warn", "Your income is below 138% of the federal poverty level for " + size + (size === 1 ? " person" : " people") + " (" + usd(1.38 * FPL(size)) + "), so you may qualify for NC Medicaid instead of a Marketplace plan."]);
    html.push(res.map(function (r) {{ return '<p class="calc-verdict is-' + r[0] + '">' + r[1] + "</p>"; }}).join(""));
    out.innerHTML = html.join("");
  }}
  var form = $("calc-form");
  form.addEventListener("input", run); form.addEventListener("change", run);
  form.addEventListener("submit", function (e) {{ e.preventDefault(); run(); }});
  run();
}})();
</script>"""

body = f"""
<h1>{QUESTION}</h1>
{byline("6 minute read", DATE_H, "Thresholds: IRS Rev. Proc. 2026-26, 2027 plan year")}

<p class="lede">Yes. If you can buy a Marketplace plan at all, an employer offer doesn't stop you. What the employer offer changes is the price: if the job plan is affordable and good enough, you cannot get a premium tax credit, so you would pay the Marketplace plan's full price. Two tests decide it, and the calculator below runs both for your numbers.</p>

<div class="takeaways">
<h2>Key takeaways</h2>
<ul>
<li><strong>The plans you can buy don't change.</strong> Every Marketplace plan in your county is open to you; the employer offer only affects the tax credit and, on Silver plans, the lower deductibles and copays.</li>
<li><strong>The 10.22% test:</strong> in 2027 a job plan is &ldquo;affordable&rdquo; if the employee's own cost for the cheapest employee-only plan is no more than 10.22% of household income.</li>
<li><strong>The 60% test:</strong> the plan must meet &ldquo;minimum value&rdquo;: pay at least 60% of covered costs and substantially cover hospital stays and doctor visits.</li>
<li><strong>An offer blocks the tax credit only if it passes both tests.</strong> Fail either one and you can get the credit if your income qualifies.</li>
<li><strong>Your spouse and children are tested separately,</strong> on the cost of family coverage, so they may qualify even when the employee does not.</li>
</ul>
</div>

<h2>Why the employer offer matters</h2>
<p>The premium tax credit is for people without access to other good coverage. Someone who can get job-based coverage, Medicare, Medicaid or CHIP generally can't get it. For job-based coverage there is an exception: if the employer's plan is too expensive for you or too thin, it doesn't count, and the Marketplace credit is available. You can still turn down an affordable job plan and buy a Marketplace plan; you just pay full price, and you give up whatever your employer contributes toward the premium.</p>

<h2>Test 1: is it affordable? (10.22% of household income)</h2>
<p>For 2027 coverage, an employer offer is affordable if the employee's share of the premium for the <strong>cheapest employee-only plan</strong> the employer offers is no more than <strong>10.22% of household income</strong>. The IRS sets the percentage each year; it was 9.96% for 2026.</p>
<ul>
<li><strong>Household income</strong> is the modified adjusted gross income of everyone on your tax return, not just the employee's pay.</li>
<li><strong>Use the cheapest employee-only plan,</strong> even if you would choose a richer plan or need family coverage.</li>
<li><strong>Example:</strong> with household income of $60,000, the limit is $6,132 a year, or $511 a month. An employee-only plan that costs $95 every two weeks ($206 a month) is affordable, so the employee gets no tax credit.</li>
</ul>

<h3>Spouses and children: the family test</h3>
<p>Since 2023 the IRS judges family members on what the employee would pay for <strong>family coverage</strong>, not employee-only coverage (the fix for the &ldquo;family glitch&rdquo;). If adding the family costs more than 10.22% of household income, the spouse and children can get a Marketplace tax credit even though the employee cannot. In the example above, if family coverage costs $420 every two weeks ($910 a month, 18.2% of income), the employee stays on the job plan and the spouse and children can buy a Marketplace plan with a tax credit.</p>

<h2>Test 2: does it meet minimum value? (60%)</h2>
<p>A job plan meets minimum value if it is designed to pay at least <strong>60% of the total cost of covered care</strong> for a typical group of people, and it substantially covers <strong>hospital stays and doctor visits</strong>. That is about the level of a Bronze Marketplace plan. Most employer plans meet it; the ones that don't are usually low-cost plans built around preventive care, or plans without hospital coverage. You don't have to calculate it yourself: the plan's Summary of Benefits and Coverage says whether it meets the Minimum Value Standards, and your employer can complete HealthCare.gov's <a href="{HC_TOOL}" target="_blank" rel="noopener">Employer Coverage Tool</a> for you.</p>

{CALC}

<h2>What the HealthCare.gov checkbox means</h2>
<p>When you preview plans on HealthCare.gov, it asks whether each person is &ldquo;eligible for health coverage through a job, Medicare, Medicaid, or CHIP.&rdquo; Checking the box tells HealthCare.gov that person can't get a tax credit, so the prices it shows for them are full price. It does not change which plans you see. The checkbox can't ask about the two tests, so for a job offer, check it only if the job plan is affordable and meets minimum value. If someone with an expensive job plan checks it, the estimate will be higher than what they would actually pay. Our <a href="{APP}" target="_blank" rel="noopener">Covanu tool</a> doesn't ask this question; it assumes no one has another offer, so tell us about any job plan when we talk.</p>

<h2>Before you switch from a job plan</h2>
<ol>
<li><strong>Run both tests</strong> for the employee and, separately, for the family.</li>
<li><strong>Count the employer's contribution.</strong> A job plan's premium usually comes out of pay before taxes and the employer pays part of it; a Marketplace premium is paid with after-tax dollars.</li>
<li><strong>Check the timing.</strong> You can enroll in a Marketplace plan during open enrollment, November 1 to January 15 in North Carolina, or within 60 days of losing job coverage. Dropping a job plan by choice outside open enrollment is not a reason for a special enrollment period.</li>
<li><strong>Compare the networks and drug lists,</strong> not just the premiums; see our <a href="/counties/">county guides</a> and <a href="/questions/bronze-vs-silver-medications/">Bronze vs. Silver when you take medications</a>.</li>
</ol>

{cta("See what a Marketplace plan would cost you", "Enter your county, ages and income and our Covanu tool shows every plan with your subsidy applied. If a job plan is part of the picture, book a call and we'll run the tests together. Our help is free.")}

{author_box()}

{sources([
    f'<a href="{IRS_RP}" target="_blank" rel="noopener">IRS Rev. Proc. 2026-26</a>: the 2027 required contribution percentage (10.22%) for employer coverage affordability.',
    f'<a href="{IRS_FAMILY}" target="_blank" rel="noopener">IRS, final regulations fixing the &ldquo;family glitch&rdquo;</a> (October 2022): family members tested on the cost of family coverage from 2023.',
    f'<a href="{ECFR}" target="_blank" rel="noopener">26 CFR 1.36B-2</a>: eligibility for the premium tax credit, affordability and minimum value.',
    f'<a href="{HC_JOB}" target="_blank" rel="noopener">HealthCare.gov, Options if you have job-based coverage</a>.',
    f'<a href="{HC_TOOL}" target="_blank" rel="noopener">HealthCare.gov Employer Coverage Tool</a>.',
    f'<a href="{HC_HRA}" target="_blank" rel="noopener">HealthCare.gov, Individual coverage HRAs</a>.',
    'HHS 2026 poverty guidelines ($15,960 for one person plus $5,680 for each additional person), used for 2027 Marketplace coverage.',
])}
"""

page(PATH, TITLE, DESC, "/questions/", CRUMBS, body, faq=FAQ, reading="6 minute read", date=DATE)
