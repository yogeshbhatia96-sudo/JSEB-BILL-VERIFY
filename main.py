from kivy.app import App
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

# ---- Fixed constants (white cells in the sheet) ----
RATE = 6.4          # rate (per govt unit)
DUTY_RATE = 4.21    # duty rate per unit
PENALTY_FACTOR = 1.5

APP_TITLE = "JSEB ELECTRICITY BILL CALCULATOR"
MADE_BY = "Made by Yogesh"

INPUTS = [
    ("kwh_curr", "kWh Current"),
    ("kwh_prev", "kWh Previous"),
    ("kvah_curr", "kVAh Current"),
    ("kvah_prev", "kVAh Previous"),
    ("kva_curr", "kVA Current"),
    ("mult", "Multiplying Factor"),
    ("cd", "Contract Demand"),
    ("hrs", "Hours of Supply"),
    ("lf", "Load Factor (on bill)"),
]

BG = (0.07, 0.09, 0.13, 1)
CYAN = (0.0, 0.9, 0.95, 1)
WHITE = (1, 1, 1, 1)


def calculate(v):
    kwh_diff = v["kwh_curr"] - v["kwh_prev"]
    kvah_diff = v["kvah_curr"] - v["kvah_prev"]
    mult = v["mult"]

    penalty_rate = mult * PENALTY_FACTOR
    kwh_units = kwh_diff * mult
    kvah_units = kvah_diff * mult
    max_demand = v["kva_curr"]
    kva_units = max_demand * mult
    pf = kwh_diff / kvah_diff if kvah_diff else 0
    energy_charge = kvah_units * RATE
    demand_charge = mult * v["cd"]
    penalty = max(0.0, (kva_units - v["cd"]) * penalty_rate)
    elec_duty = (DUTY_RATE * kvah_units) / 100
    denom = v["lf"] * v["hrs"]
    peak_kw = kwh_units / denom if denom else 0

    return [
        ("Contract Demand Penalty Rate", penalty_rate),
        ("kWh (Prev - Curr)", kwh_diff),
        ("kWh Units", kwh_units),
        ("kVAh (Prev - Curr)", kvah_diff),
        ("kVAh Units", kvah_units),
        ("Max Demand (kVA)", max_demand),
        ("kVA Units", kva_units),
        ("Power Factor (PF)", pf),
        ("Energy Charge", energy_charge),
        ("Demand Charge", demand_charge),
        ("Penalty", penalty),
        ("Electrical Duty", elec_duty),
        ("Peak kW", peak_kw),
    ]


def left_label(text, color=WHITE, bold=False, size=15):
    lbl = Label(text=text, color=color, bold=bold, font_size=dp(size),
                halign="left", valign="middle")
    lbl.bind(size=lambda i, s: setattr(i, "text_size", s))
    return lbl


class BillApp(App):
    title = APP_TITLE

    def build(self):
        Window.clearcolor = BG
        root = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))

        head = Label(text=APP_TITLE, bold=True, color=CYAN, font_size=dp(20),
                     size_hint_y=None, height=dp(60), halign="center",
                     valign="middle")
        head.bind(size=lambda i, s: setattr(i, "text_size", s))
        root.add_widget(head)

        scroll = ScrollView()
        grid = GridLayout(cols=1, spacing=dp(6), size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))

        grid.add_widget(self._section("ENTER READINGS"))
        self.fields = {}
        for key, label in INPUTS:
            row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
            row.add_widget(left_label(label, CYAN, True))
            ti = TextInput(multiline=False, input_filter="float",
                           input_type="number", halign="right",
                           background_color=(0.0, 0.8, 0.85, 1),
                           foreground_color=(0, 0, 0, 1),
                           padding=(dp(8), dp(12)), size_hint_x=0.5)
            ti.bind(text=lambda *a: self.update())
            self.fields[key] = ti
            row.add_widget(ti)
            grid.add_widget(row)

        grid.add_widget(self._section("CALCULATED RESULTS"))
        self.result_box = GridLayout(cols=1, spacing=dp(4),
                                     size_hint_y=None)
        self.result_box.bind(minimum_height=self.result_box.setter("height"))
        grid.add_widget(self.result_box)

        btn = Button(text="CLEAR ALL", size_hint_y=None, height=dp(48),
                     background_color=(0.8, 0.2, 0.2, 1))
        btn.bind(on_release=self.clear)
        grid.add_widget(btn)

        foot = Label(text=MADE_BY, color=(0.7, 0.7, 0.7, 1),
                     size_hint_y=None, height=dp(40), italic=True)
        grid.add_widget(foot)

        scroll.add_widget(grid)
        root.add_widget(scroll)
        self.update()
        return root

    def _section(self, text):
        lbl = Label(text=text, bold=True, color=(1, 0.8, 0.2, 1),
                    size_hint_y=None, height=dp(36), halign="left",
                    valign="middle")
        lbl.bind(size=lambda i, s: setattr(i, "text_size", s))
        return lbl

    def update(self):
        self.result_box.clear_widgets()
        try:
            vals = {k: float(f.text) for k, f in self.fields.items()}
        except ValueError:
            self.result_box.add_widget(
                left_label("Fill all blue fields to see results", size=14))
            self.result_box.children[0].size_hint_y = None
            self.result_box.children[0].height = dp(40)
            return
        for name, val in calculate(vals):
            row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(8))
            row.add_widget(left_label(name))
            v = Label(text=f"{val:,.4f}" if "PF" in name else f"{val:,.2f}",
                      color=(0.6, 1, 0.6, 1), bold=True, halign="right",
                      valign="middle", font_size=dp(16), size_hint_x=0.5)
            v.bind(size=lambda i, s: setattr(i, "text_size", s))
            row.add_widget(v)
            self.result_box.add_widget(row)

    def clear(self, *_):
        for f in self.fields.values():
            f.text = ""


if __name__ == "__main__":
    BillApp().run()
