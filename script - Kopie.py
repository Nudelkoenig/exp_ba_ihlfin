"""
You can run the experiment by executing the following command in a 
terminal from inside the experiment directory::

    $ alfred3 run

Refer to the alfred documentation for more guidance.
"""

import alfred3 as al
import alfred3_interact as ali
from thesmuggler import smuggle
import random
import numpy as np
import statistics
from matplotlib.figure import Figure

# External Sources

content = smuggle("files/content.py")
informed_consent = smuggle("files/informed_consent.py")
registration = smuggle("files/exp_registration.py")
screening = smuggle("files/exp_screening.py")

# Experiment Code

exp = al.Experiment()

@exp.setup
def setup(exp):
    exp.progress_bar = al.ProgressBar(show_text=True, bar_height="10px", progress_base="pages")
    # For an experiment with match making, we want to reduce the default timeout

    exp.session_timeout = 60 * 60 * 2  # 60 * 60 * 24 is the default value

    # Proof of concept: Combining the ListRandomizer with different MatchMaker specs

    trial_data = []


    quiz_data = exp.read_csv_tolist(
        exp.subpath("files/quiz_questions.csv")
    )


    for count, task in enumerate(quiz_data):
        if count == 0:
            continue  # Remove the first row of data (CSV Header)

        trial = {
            "task": task.pop(0),
            "label": task.pop(0),
            "true_value": task.pop(0),
            # The following list comprehension converts all estimates to numeric
            # and removes empty cells at the row end. The sample is drawn from
            # the result
            "estimates": int(round(*np.random.normal(loc=int(task.pop(0)), scale = int(task.pop(0)), size=1), int(task.pop(0))))

        }

        if trial["estimates"] <= 0:
            trial["estimates"] = 1

        trial_data.append(trial)
        print(trial["estimates"])

    random.shuffle(trial_data)  # Random order of trials for each matched dyad

    exp.adata["trial_data"] = trial_data


    # Set MatchMaker
    roles = ["judge", "advisor"]
    vision_strat = ali.ParallelSpec(*roles, nslots=100, name="vision_strat")
    vision_nostrat = ali.ParallelSpec(*roles, nslots=100, name="vision_nostrat")
    novision_strat = ali.ParallelSpec(*roles, nslots=100, name="novision_strat")
    novision_nostrat = ali.ParallelSpec(*roles, nslots=100, name="novision_nostrat")


    exp.plugins.mm = ali.MatchMaker(
        vision_strat, vision_nostrat, novision_strat, novision_nostrat,
        exp=exp
    )

class Match(ali.WaitingPage):
    title = "Bitte haben Sie einen Moment Geduld"
    name = "matching_page"
    wait_msg = content.matching

    wait_timeout = 10 * 60

    def wait_for(self):
        group = self.exp.plugins.mm.match_random()
        self.exp.plugins.group = group
        return True


class Success(al.Page):
    title = "Randomization-Check"
    name = "success_page"

    def on_first_show(self):
        group = self.exp.plugins.group
        role = group.me.role

        self += al.Alert(
            f"Rolle: <b>{role}</b><br> Condition: <b>{self.exp.condition}</b>",
            width="wide"
        )


class LandingPage(al.Page):
    name = "landing_page"
    title = content.landing_page_title

    def on_exp_access(self):
        self += al.Text(
            content.welcome_instruction,
            width="wide"
        )

    def on_first_show(self):
        group = self.exp.plugins.group
        role = group.me.role
        # determine condition
        self.exp.condition = group.spec_name
        cond = self.exp.condition

        if role == "judge":
            self.exp.adata["role"] = "judge"
        elif role == "advisor":
            self.exp.adata["role"] = "advisor"

        if role == "judge" and cond == "vision_strat":
            self.exp.adata["custom_condition"] = "01"
        elif role == "judge" and cond == "vision_nostrat":
            self.exp.adata["custom_condition"] = "02"
        elif role == "judge" and cond == "novision_strat":
            self.exp.adata["custom_condition"] = "03"
        elif role == "judge" and cond == "novision_nostrat":
            self.exp.adata["custom_condition"] = "04"
        elif role == "advisor" and cond == "vision_strat":
            self.exp.adata["custom_condition"] = "05"
        elif role == "advisor" and cond == "vision_nostrat":
            self.exp.adata["custom_condition"] = "06"
        elif role == "advisor" and cond == "novision_strat":
            self.exp.adata["custom_condition"] = "07"
        elif role == "advisor" and cond == "novision_nostrat":
            self.exp.adata["custom_condition"] = "08"


class ScenarioPage(al.Page):
    name = "scenario_page"
    title = content.scenario_title

    def on_exp_access(self):
        self += al.Alert(content.info_alle, category="dark")

    def on_first_show(self):
        if self.exp.adata["role"] == "judge":
            self += al.Text(content.info_judge)
        elif self.exp.adata["role"] == "advisor":
            self += al.Text(content.info_advisor)
        else:
            print("Something went wrong by condition determination!")


class TaskPage(al.WidePage):
    name = "task_page"
    title = content.task_title

    def on_first_show(self):
        cond = self.exp.condition
        group = self.exp.plugins.group
        role = group.me.role

        if role == "judge":
            if cond == "vision_strat":
                self += al.Text(content.instruction_judge_vision_strat)
            elif cond == "vision_nostrat":
                self += al.Text(content.instruction_judge_vision_nostrat)
            elif cond == "novision_strat":
                self += al.Text(content.instruction_judge_novision_strat)
            elif cond == "novision_nostrat":
                self += al.Text(content.instruction_judge_novision_nostrat)

        elif role == "advisor":
            if cond == "vision_strat":
                self += al.Text(content.instruction_advisor_vision_strat)
            elif cond == "vision_nostrat":
                self += al.Text(content.instruction_advisor_vision_nostrat)
            elif cond == "novision_strat":
                self += al.Text(content.instruction_advisor_novision_strat)
            elif cond == "novision_nostrat":
                self += al.Text(content.instruction_advisor_novision_nostrat)

        else:
            print("Something went wrong by condition determination!")


class InitialEstimate(al.Page):
    def on_first_show(self):
        count, trial = self.vargs["trial_data"]
        group = self.exp.plugins.group
        role = group.me.role

        self += al.Value(
                value=trial['task'],
                name=f'trial_{count+1:02d}_task',
                description=f'Task in trial {count+1:02d} (randomized for each '
                            f'participant)'
            )

        self += al.Value(
                value=trial['true_value'],
                name=f'trial_{count + 1:02d}_true_value',
                description=f'True value for task in trial {count+1:02d}'
            )


        self += al.NumberEntry(
                name=f'trial_{count+1:02d}_initial_estimate',
                ndecimals=0,
                min=0,
                leftlab=al.Label("Ihre Schätzung:", align="right"),
                align="center",
                width="wide",
                layout=(5, 4),
                force_input=True,
                description=f'Initial calorie estimate for trial {count+1:02d} (Bitte '
                            f'schätzen Sie den Kaloriengehalt des dargestellten '
                            f'Gerichts)'
            )

        self += al.Hline()

        self += al.Text(
                "Gib bitte an, wie sicher du dir bist, dass deine Schätzung "
                "nicht mehr als 10 Prozent von dem tatsächlichen Wert abweicht",
                align="center",
                width="wide"
            )

        self += al.SingleChoiceButtons(
                "sehr unsicher",
                "unsicher",
                "eher unsicher",
                "weder noch",
                "eher sicher",
                "sicher",
                "sehr sicher",
                name=f'trial_{count + 1:02d}_initial_confidence',
                align="center",
                font_size="normal",
                width="wide",
                force_input=True,
                description=f'Initial confidence rating for trial {count + 1:02d} '
                            f'(Geben Sie bitte an, wie sicher Sie sich sind, dass Ihre '
                            f'finale Schätzung nicht mehr als 10 Prozent von dem '
                            f'tatsächlichen Wert abweicht)'
            )


class OtherEstimate(ali.WaitingPage):
    def wait_for(self):
        """
        Returns True, if a value for 'drink' is present for each
        group member.
        """
        count, trial = self.vargs["trial_data"]
        g = self.exp.plugins.group
        role = g.me.role
        estimates = [m.values.get(f"trial_{count+1:02d}_initial_estimate") for m in g.members()]
        return all(estimates)

class PhaseTwoFinalEstimate(al.Page):
    def on_first_show(self):
        count, trial = self.vargs["trial_data"]
        group = self.exp.plugins.group
        role = group.me.role

        # Final Estimate Page: Compute Advice Aggregate


        self += al.Value(
            value=trial['estimates'],
            name=f'trial_{count + 1:02d}_adv_values',
            description=f"Python list of all estimates used for advice in "
                        f"trial {count + 1:02d}"
        )




        self += al.Text(
            f"Ihre erste Schätzung:<b> "
            f"{round(self.exp.values[f'trial_{count + 1:02d}_initial_estimate'])}"
            f"</b>",
            align="center"
        )

        self += al.Hline()




        # Let's prettify the following text
        adv_text = "<b>die Schätzung</b>, einer anderen " \
                   "Person, die zuvor ebenfalls eine Schätzung für diese Frage " \
                   "abgegeben hat"

        for m in group.members():
            if role == "advisor"":
                adv_display = trial[''

        adv_display = trial['adv_estimate']

        self += al.Text(
            f"Sie erhalten nun als Ratschlag {adv_text}:<br><br><b>"
            f"{adv_display}</b><br>",
            align="center",
            width="wide"
        )

        self += al.Hline()

        self += al.Text(
            "Bitte geben Sie nun Ihre finale Schätzung ab",
            align="center",
            width="wide"
        )

        self += al.NumberEntry(
            name=f'trial_{count + 1:02d}_final_estimate',
            ndecimals=0,
            min=0,
            leftlab=al.Label("Ihre finale Schätzung:", align="right"),
            align="center",
            width="wide",
            layout=(5, 4),
            force_input=True,
            description=f'Final calorie estimate (after receiving advice) in '
                        f'trial {count + 1:02d} (Bitte geben Sie nun Ihre finale '
                        f'Schätzung der Kalorienzahl ab)'
        )

        self += al.Hline()

        self += al.Text(
            "Geben Sie bitte an, wie sicher Sie sich sind, dass Ihre finale Schätzung "
            "nicht mehr als 10 Prozent vom tatsächlichen Wert abweicht",
            align="center",
            width="wide"
        )

        self += al.SingleChoiceButtons(
            "sehr unsicher",
            "unsicher",
            "eher unsicher",
            "weder noch",
            "eher sicher",
            "sicher",
            "sehr sicher",
            name=f'trial_{count + 1:02d}_final_confidence',
            align="center",
            font_size="normal",
            width="wide",
            force_input=True,
            description=f'Final confidence rating in trial {count + 1:02d} '
                        f'(Geben Sie bitte an, wie sicher Sie sich sind, dass Ihre '
                        f'finale Schätzung nicht mehr als 10 Prozent von der '
                        f'tatsächlichen Kalorienzahl abweicht)'
        )


class FeedbackPage(al.Page):
    def on_first_show(self):
        apes = []

        for count, trial in enumerate(self.exp.adata['trial_data']):
            fin_estimate = self.exp.values[f"trial_{count + 1:02d}_final_estimate"]
            true_value = self.exp.values[f'trial_{count + 1:02d}_true_value']

            # Absolute Percentage Errors
            apes.append(abs((float(true_value)-fin_estimate)/float(true_value))*100)

        # Randomly select one APE to determine winning chance bonus
            self.exp.adata["payout"] = random.sample(apes, 1)[0]

        mape = statistics.mean(apes)

        self += al.Value(
            mape,
            name="mape",
            description="Participant mean absolute percentage error for final "
                        "estimates over all trials"
        )

        # Graphic generation

        mapes_others = []

        for participant in self.exp.all_exp_data:
            if "mape" in participant:
                if participant["exp_session_id"] is not self.exp.session_id:
                    if participant["exp_version"] == self.exp.version:
                        mapes_others.append(participant["mape"])

        if not len(mapes_others) < 2:

            # Compute necessary variables

            int_mape_list = [round(i) for i in mapes_others]
            mean_mape = statistics.mean(int_mape_list)
            sd_mape = statistics.stdev(int_mape_list)
            mean_plus_three_sd = mean_mape + (3 * sd_mape)
            mean_minus_three_sd = mean_mape - (3 * sd_mape)

            # Remove outliers by a 3 stdev criterion

            for i, r in enumerate(int_mape_list, 1):
                if r < mean_minus_three_sd:
                    int_mape_list.remove(r)
                elif r > mean_plus_three_sd:
                    int_mape_list.remove(r)
                else:
                    pass

            # Graphic generation starts here

            fig = Figure()
            ax = fig.add_subplot()
            ax.hist(
                int_mape_list,
                bins=range((min(int_mape_list) - 10), (max(int_mape_list) + 10)),
                rwidth=0.8,
                align="left",
            )
            ax.set_xlabel("MAPE in %")
            ax.set_ylabel("Häufigkeit (Anzahl)")
            ax.set_title(
                f"Schätzleistung der bisherigen {len(mapes_others)} Teilnehmenden"
            )
            # The following line is only necessary on the feedback page
            ax.axvline(x=mape, color="turquoise", linewidth=3, linestyle="--")
            ax.text(
                mape,
                1,
                "Ihr MAPE",
                horizontalalignment="center",
                verticalalignment="top",
                rotation=90,
            )

            # Add description text
            self += al.Alert(
                text=content.graphic_feedback,
                category="dark",
                width="wide"
            )

            # Add plot to page
            self += al.MatPlot(fig=fig)

        else:
            mapes_others = "Bisher keine Daten vorhanden"

            feedback_text = content.feedback_text.format(
                mape_self=round(mape, 2),
                mape_others=mapes_others
            )

            self += al.Text(
                feedback_text,
                width="wide"
            )


# @exp.member
# class Success(al.Page):
#
#     def on_first_show(self):
#         group = self.exp.plugins.group
#         role = group.me.role
#
#         self += al.Text(
#             f"Successfully matched to role: {role} in condition: {self.exp.condition}"
#         )


@exp.member
class ExperimentStart(al.ForwardOnlySection):
    def on_exp_access(self):
        landing_page = al.Page(
            name='landing_page',
            title='Informationen zur Studie'
        )

        landing_page += al.Text(
            content.welcome_instruction,
            width="wide"
        )

        self += landing_page

        consent_page = informed_consent.InformedConsent(
            content=content.informed_consent_content,
            info_sheet_path=self.exp.subpath("files/info_sheet.pdf"),
            name="informed_consent"
        )

        self += consent_page

        self += screening.ScreeningPage(
            mortimer_url="https://alfredo3.psych.bio.uni-goettingen.de/mortimer3",
            content=content.screening_page_content,
        )


@exp.member
class PhaseOneInstruction(al.RevisitSection):
    def on_exp_access(self):
        instr_page = al.Page(
            name='phase_one_instruction',
            title='Instruktion zum ersten Versuchsabschnitt'
        )

        instr_page += al.Html(
            content.phase_one_instruction,
            width="wide"
        )

        self += instr_page


@exp.member
class PhaseOne(al.ForwardOnlySection):
    def on_exp_access(self):

        # The trial data is received from ExperimentSession to generate the content
        for count, trial in enumerate(self.exp.adata['trial_data']):
            trial_page = al.Page(
                name=f'p1_trial_{count+1:02d}',
                title=f'Aufgabe {count+1}: {trial["label"]}'
            )

            trial_page += al.Value(
                value=trial['task'],
                name=f'trial_{count+1:02d}_task',
                description=f'Task in trial {count+1:02d} (randomized for each '
                            f'participant)'
            )

            trial_page += al.Value(
                value=trial['true_value'],
                name=f'trial_{count + 1:02d}_true_value',
                description=f'True value for task in trial {count+1:02d}'
            )


            trial_page += al.NumberEntry(
                name=f'trial_{count+1:02d}_initial_estimate',
                ndecimals=0,
                min=0,
                leftlab=al.Label("Ihre Schätzung:", align="right"),
                align="center",
                width="wide",
                layout=(5, 4),
                force_input=True,
                description=f'Initial calorie estimate for trial {count+1:02d} (Bitte '
                            f'schätzen Sie den Kaloriengehalt des dargestellten '
                            f'Gerichts)'
            )

            trial_page += al.Hline()

            trial_page += al.Text(
                "Gib bitte an, wie sicher du dir bist, dass deine Schätzung "
                "nicht mehr als 10 Prozent von dem tatsächlichen Wert abweicht",
                align="center",
                width="wide"
            )

            trial_page += al.SingleChoiceButtons(
                "sehr unsicher",
                "unsicher",
                "eher unsicher",
                "weder noch",
                "eher sicher",
                "sicher",
                "sehr sicher",
                name=f'trial_{count + 1:02d}_initial_confidence',
                align="center",
                font_size="normal",
                width="wide",
                force_input=True,
                description=f'Initial confidence rating for trial {count + 1:02d} '
                            f'(Geben Sie bitte an, wie sicher Sie sich sind, dass Ihre '
                            f'finale Schätzung nicht mehr als 10 Prozent von dem '
                            f'tatsächlichen Wert abweicht)'
            )

            self += trial_page

@exp.member
class PhaseTwoInstruction(al.ForwardOnlySection):
    def on_exp_access(self):

        instr_page = al.Page(
            name='phase_two_instruction',
            title='Instruktion zum zweiten Versuchsabschnitt'
        )


        instr_page += al.Html(
            content.phase_two_instruction,
            width="wide"
        )


        self += instr_page


@exp.member
class PhaseTwo(al.ForwardOnlySection):  # With Initial and Final Confidence!
    def on_exp_access(self):

        # The trial data is received from ExperimentSession to generate the content
        for count, trial in enumerate(self.exp.adata['trial_data']):

            # Add Final Estimate Page

            self += PhaseTwoFinalEstimate(
                name=f'p2_trial_{count + 1:02d}',
                title=f'Aufgabe {count + 1}: {trial["label"]}',
                vargs={"trial_data": (count, trial)}
            )


@exp.member
class ExperimentFinish(al.ForwardOnlySection):
    def on_exp_access(self):
        # "".join(content.s.splitlines()) will remove newlines from the resulting
        # codebook descriptions. We will replace "s" with the respective content string

        final_questions = al.Page(
            name="final_questions",
            title="Abschlussfragebogen"
        )

        final_questions += al.Text(
            "Bitte beantworte die folgenden, abchließenden Fragen"
        )

        final_questions += al.Text(content.final_own_accuracy)

        final_questions += al.SingleChoiceButtons(
            "gar nicht akkurat",
            "nicht akkurat",
            "wenig akkurat",
            "weder noch",
            "eher akkurat",
            "akkurat",
            "sehr akkurat",
            name=f'own_accuracy',
            align="center",
            font_size="normal",
            width="wide",
            force_input=True,
            description=f'Follow-Up: Participant own accuracy rating '
                        f'({"".join(content.final_own_accuracy.splitlines())})'
        )

        final_questions += al.Text(content.final_advice_accuracy)

        final_questions += al.SingleChoiceButtons(
            "viel weniger akkurat",
            "weniger akkurat",
            "eher weniger akkurat",
            "gleich akkurat",
            "eher akkurater",
            "akkurater",
            "viel akkurater",
            name=f'adv_accuracy',
            align="center",
            font_size="normal",
            width="wide",
            force_input=True,
            description=f'Follow-Up: Participant relative advice accuracy rating '
                        f'({"".join(content.final_advice_accuracy.splitlines())})'
        )

        final_questions += al.Hline()

        final_questions += al.Text(
            "Wir möchten dich bitten, noch einige demografische Angaben zu machen."
        )

        final_questions += al.TextEntry(
            leftlab=al.Label("Bitte gib das Geschlecht an, zu dem du dich "
                             "zugehörig fühlst", align="left"),
            name="gender",
            force_input=False,
            layout=(3, 3),
            description='Participant gender as text entry'
        )

        final_questions += al.NumberEntry(
            leftlab=al.Label("Bitte gib dein Alter an", align="left"),
            suffix="Jahre",
            name="age",
            min=1,
            max=100,
            ndecimals=0,
            force_input=True,
            layout=(3, 3),
            description='Participant age'
        )

        final_questions += al.TextEntry(
            leftlab=al.Label("Bitte gib deine derzeitige Beschäftigung an" ,
                             align="left"),
            force_input=True,
            name="occupation",
            layout=(3, 3),
            description='Participant occupation'
        )
        final_questions += al.TextEntry(
            leftlab=al.Label("Sofern du studierst, gib bitte zusätzlich dein "
                             "Studienfach an", align="left"),
            force_input=False,
            name="subject",
            layout=(3, 3),
            description='For students only: Subject of studies'
        )

        self += final_questions

        self += FeedbackPage(
            name="feedback_page",
            title="Informationen zu Deiner Schätzleistung"
        )

        self += registration.SelectionPage(
            content=content.registration_selection_content,
        )

        self += registration.RegistrationPage(
            content=content.registration_page_content,
        )

        srsi_page = al.Page(
            name="srsi",
            title="Abschlussfrage zur Verwendung Deiner Daten"
        )

        srsi_page += al.Text(
            text=content.srsi,
            width="wide",
            align="center",
        )

        srsi_page += al.Text(
            text=content.srsi_question,
            width="wide",
            align="center",
        )

        srsi_page += al.SingleChoiceButtons(
            "Starke Ablehnung",
            "Ablehnung",
            "Eher Ablehnung",
            "Weder noch",
            "Eher Zustimmung",
            "Zustimmung",
            "Starke Zustimmung",
            name="srsi",
            force_input=True,
            align="center",
            vertical=True,
            width="narrow",
            description='Participant quality of data rating. Self-reported single item '
                        '(SRSI) indicator from Meade and Craig (2012) and Ward and '
                        'Pond (2015): Sollten wir Ihrer ehrlichen Meinung nach Ihre '
                        'Daten in unseren Analysen dieser Studie verwenden?'
        )

        self += srsi_page

        debriefing = al.Page(
            name="debriefing_page",
            title="Abschließende Informationen zum Versuch"
        )

        debriefing += al.Text(
            content.debriefing_text,
            width="wide"
        )

        self += debriefing

@exp.as_final_page
class EndPage(al.Page):
    title = 'Erhebungsende'

    def on_exp_access(self):
        self += al.Text(content.end_text)

        self += al.WebExitEnabler()


if __name__ == "__main__":
    exp.run(test=False)
