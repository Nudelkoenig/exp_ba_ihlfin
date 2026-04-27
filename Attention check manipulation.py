import alfred3 as al
import alfred3_interact as ali
from thesmuggler import smuggle
import random

# External Sources

content = smuggle("files/content.py")
informed_consent = smuggle("files/informed_consent.py")
registration = smuggle("files/exp_registration.py")
screening = smuggle("files/exp_screening.py")

exp = al.Experiment()


@exp.setup
def setup(exp):

    roles = ["judge", "advisor"]
    block_blind = ali.ParallelSpec(*roles, nslots=44, name="block_blind")

    exp.plugins.mm = ali.MatchMaker(block_blind, exp=exp,
                                    ping_timeout=45)


exp.admin += ali.MatchMakerMonitoring("plugins.mm", name="monitor")
class InstructionPagePhase1(al.Page):
    name = "instr_phase_1"
    title = content.instr_phase_1_title

    def on_first_show(self):
        group = self.exp.plugins.group
        role = group.me.role
        if role == "judge":
            self += al.Text(
                name="instr_phase_1_judge_block_aware", text=content.phase_one_instruction_judge_block_aware
            )
            self += al.Image(
                path=self.exp.path/"files/judge_block_aware.png",
                position="center",
                name=f"image_judge_block_aware",
                align="left",
                width="full",
            )
            self += al.Text(
                name="instr_phase_1_greeting", text=content.phase_one_instruction_greeting
            )
        elif role == "advisor":
            self += al.Text(
                name="instr_phase_1_advisor_block_aware", text=content.phase_one_instruction_advisor_block_aware
            )
            self += al.Image(
                path=self.exp.path/"files/adv_block_aware.png",
                position="center",
                name=f"image_advisor_block_aware",
                align="left",
                width="full",
            )
            self += al.Text(
                name="instr_phase_1_greeting", text=content.phase_one_instruction_greeting
            )


class InstructionCheckPage(al.Page):
    def on_first_show(self):
        group = self.exp.plugins.group
        role = group.me.role

        self += al.Text("Im Folgenden haben wir einige Fragen an dich bezüglich des Experiments an dem du gleich"
                        " arbeiten wirst.", align="center", width="wide")

        self += al.Hline()

        self += al.Text("Was ist deine Aufgabe bei der folgenden Studie?", align="center", width="wide")

        self += al.SingleChoiceButtons("Allgemeinwissensfragen beantworten",
                                       "Flusslängen schätzen",
                                       "Kaloriengehalt von Lebensmittel schätzen",
                                       name=f'instruction_check_1',
                                       align="center",
                                       font_size="normal",
                                       width="wide",
                                       force_input=True,
                                       description=f'Instruction check 1 '
                                                   f'(What is your task in this experiment)'
                                       )

        self += al.Hline()

        self += al.Text("Welche Informationen werden mit deinem:r Partner:in geteilt?", align="center", width="wide")

        self += al.SingleChoiceButtons("Meine Schätzungen",
                                       "Meine Sicherheit bei meinen Schätzungen",
                                       "gar keine Informationen über meine Schätzungen",
                                       name=f'instruction_check_2',
                                       align="center",
                                       font_size="normal",
                                       width="wide",
                                       force_input=True,
                                       description=f'Instruction check 2 '
                                                   f'(Which Information does your partner see?)'
                                       )

        self += al.Hline()

        self += al.Text("Mit wem arbeitest du zusammen?", align="center", width="wide")

        self += al.SingleChoiceButtons("Mit allen Personen in diesem Raum",
                                       "Wechselnd, immer mit einer anderen Person",
                                       "mit einer festen Person hier im Raum",
                                       name=f'instruction_check_3',
                                       align="center",
                                       font_size="normal",
                                       width="wide",
                                       force_input=True,
                                       description=f'Instruction check 3'
                                                   f'(Who are you going to work with?)'
                                       )

        self += al.Hline()

        self += al.Text("Was sind die Ratschläge?", align="center", width="wide")

        self += al.SingleChoiceButtons("Meine Schätzungen, die meinem:r Partner:in übermittelt werden",
                                       "Die Schätzungen meines:r Partner:in, die ich erhalten",
                                       "Die Schätzungen von Personen die bereits früher an der Studie "
                                       "teilgenommen haben",
                                       name=f'instruction_check_4',
                                       align="center",
                                       font_size="normal",
                                       width="wide",
                                       force_input=True,
                                       description=f'Instruction check 4'
                                                   f'(What is the advice?)'
                                       )

        if role == "judge":
            self += al.Hline()

            self += al.Text("Wann macht der:die Ratgeber:in die Schätzungen, die als Ratschläge übermittelt werden?",
                            align="center", width="wide")

            self += al.SingleChoiceButtons("Die Ratschläge stammen von einer Person, die in einer vergangenen Sitzung "
                                           "an dem Experiment teilgenommen hat",
                                           "Der:die Ratgeber:in gibt alle Ratschläge ab, bevor ich mit meinen Schätzungen "
                                           "beginne",
                                           "Der:die Ratgeber:in gibt bei jeder Aufgabe, parallel mit meiner ersten Schätzung, "
                                           "seinen Ratschlag ab",
                                           name=f'instruction_check_5',
                                           align="center",
                                           font_size="normal",
                                           width="wide",
                                           force_input=True,
                                           description=f'Instruction check 5'
                                                       f'(Can the advisor react?)'
                                           )
        else:
            self += al.Hline()

            self += al.Text("Kannst du sehen, was dein:e Partner:in anhand deines Ratschlags für eine finale "
                            "Schätzung trifft?",
                            align="center", width="wide")

            self += al.SingleChoiceButtons(
                "Nein, bei keiner Aufgabe",
                "Ja, bei manchen Aufgaben",
                "Ja, bei jeder Aufgabe",
                name=f'instruction_check_6',
                align="center",
                font_size="normal",
                width="wide",
                force_input=True,
                description=f'Instruction check 6'
                            f'(Can you see the final estimate of the judge?)'
                )

    def custom_move(self):
        group = self.exp.plugins.group
        role = group.me.role
        if role == "judge":
            if self.data.get("instruction_check_1")["value"] == 1 and self.data.get("instruction_check_2")["value"]== 1 and self.data.get("instruction_check_3")["value"] == 3 and self.data.get("instruction_check_4")["value"] == 2 and self.data.get("instruction_check_5")["value"] == 3:
                self.exp.jump(to="instruction_check_success")
            else:
                return True
        elif role == "advisor":
            if self.data.get("instruction_check_1")["value"] == 1 and self.data.get("instruction_check_2")["value"] == 1 and self.data.get("instruction_check_3")["value"] == 3 and self.data.get("instruction_check_4")["value"] == 1 and self.data.get("instruction_check_6")["value"] == 3:
                self.exp.jump(to="instruction_check_success")
            else:
                return True

# [JR] Right here I need to add a check whether participants passed the instruction check based on which
# condition and role they were assigned to.

# [JR] Then I need to implement a custom move that moves participants forward to the task if they passed the instruction
# check or moves them to an additional page that tells them they answered at least one question wrong and then moves
# them back to the instruction page.


class InstructionCheckFailPage(al.Page):
    name = "instruction_check_fail"

    def on_exp_access(self):
        self += al.Text(f"Du hast leider eine oder mehrere der Fragen zum Verständnis der Instruktionen falsch "
                        f"beantwortet. <br> <br> Klick auf 'weiter' und lies dir die Instruktionen nochmals gründlich"
                        f" durch", align="center", width="wide")

    def custom_move(self):
        self.exp.jump(to="instr_phase_1")
# [JR] Here I need another custom move back to the instruction page


class InstructionCheckSuccessPage(al.Page):
    name = "instruction_check_success"

    def on_first_show(self):
        self += al.Text(f"Du hast alle Fragen zum Verständnis der Instruktionen richtig beantwortet."
                        f"<br> <br> Klick auf 'weiter' um mit der Bearbeitung der Schätzaufgaben zu beginnen.",
                        align="center", width="wide")


class InstructionPagePhase2(al.Page):
    name = "instr_phase_2"
    title = "Instruktionen Teil 2"

    def on_first_show(self):
        group = self.exp.plugins.group
        role = group.me.role
        if self.exp.condition == "block_feedback" and role == "judge":
            self += al.Text(
                name="instr_phase_2_judge_block", text=content.phase_two_instruction_judge_block
            )

        elif self.exp.condition == "block_blind" and role == "judge":
            self += al.Text(
                name="instr_phase_2_judge_block", text=content.phase_two_instruction_judge_block
            )

        elif self.exp.condition == "block_feedback" and role == "advisor":
            self += al.Text(
                name="instr_phase_2_advisor_block_aware", text=content.phase_two_instruction_advisor_block_aware
            )


@exp.member(of_section="main")
class PhaseOne(al.Section):
    allow_forward = True
    allow_backward = False
    allow_jumpfrom = True
    allow_jumpto = True

    def on_exp_access(self):
        self += InstructionPagePhase1()
        self += InstructionCheckPage(name="instruction_check_page")
        self += InstructionCheckFailPage()
        self += InstructionCheckSuccessPage()
        self += InstructionCheckSuccessPage()