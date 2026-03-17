# Python 3.10+ removed collections.Mapping — patch before importing experta
import collections
import collections.abc
collections.Mapping = collections.abc.Mapping
collections.Callable = collections.abc.Callable
collections.MutableMapping = collections.abc.MutableMapping

from experta import *

# ---------------------------------------------------------------------------
# Facts
# ---------------------------------------------------------------------------

class Indicator(Fact):
    """Fact: code=str, status='norm'|'above'|'below'"""
    pass

# ---------------------------------------------------------------------------
# Expert system
# ---------------------------------------------------------------------------

class OAKExpert(KnowledgeEngine):

    def __init__(self):
        super().__init__()
        self.conclusions = []

    def _add(self, text: str):
        self.conclusions.append(text)

    # -----------------------------------------------------------------------
    # Single-indicator rules
    # -----------------------------------------------------------------------

    @Rule(Indicator(code="WBC", status="above"))
    def wbc_above(self):
        self._add("Лейкоцитоз: повышенное количество лейкоцитов может свидетельствовать о воспалительном процессе, бактериальной инфекции или стрессовой реакции организма.")

    @Rule(Indicator(code="WBC", status="below"))
    def wbc_below(self):
        self._add("Лейкопения: сниженное количество лейкоцитов может указывать на вирусную инфекцию, угнетение костного мозга или аутоиммунные нарушения.")

    @Rule(Indicator(code="RBC", status="above"))
    def rbc_above(self):
        self._add("Эритроцитоз: увеличение числа эритроцитов может быть компенсаторной реакцией при гипоксии или признаком полицитемии.")

    @Rule(Indicator(code="RBC", status="below"))
    def rbc_below(self):
        self._add("Снижение эритроцитов: возможный признак анемии или кровопотери.")

    @Rule(Indicator(code="HGB", status="above"))
    def hgb_above(self):
        self._add("Повышение гемоглобина: может наблюдаться при обезвоживании, полицитемии или длительном пребывании на высоте.")

    @Rule(Indicator(code="HGB", status="below"))
    def hgb_below(self):
        self._add("Снижение гемоглобина: характерный признак анемии различного происхождения — железодефицитной, B12-дефицитной или гемолитической.")

    @Rule(Indicator(code="HCT", status="above"))
    def hct_above(self):
        self._add("Повышение гематокрита: может указывать на сгущение крови вследствие обезвоживания или эритроцитоза.")

    @Rule(Indicator(code="HCT", status="below"))
    def hct_below(self):
        self._add("Снижение гематокрита: признак анемии или гиперволемии (разжижения крови).")

    @Rule(Indicator(code="MCV", status="above"))
    def mcv_above(self):
        self._add("Макроцитоз: увеличенный объём эритроцитов может свидетельствовать о дефиците витамина B12 или фолиевой кислоты.")

    @Rule(Indicator(code="MCV", status="below"))
    def mcv_below(self):
        self._add("Микроцитоз: уменьшенный объём эритроцитов типичен для железодефицитной анемии или талассемии.")

    @Rule(Indicator(code="MCH", status="below"))
    def mch_below(self):
        self._add("Снижение среднего содержания гемоглобина в эритроците: указывает на гипохромную анемию, чаще всего железодефицитную.")

    @Rule(Indicator(code="MCHC", status="below"))
    def mchc_below(self):
        self._add("Снижение средней концентрации гемоглобина: признак гипохромии эритроцитов, характерной для железодефицитной анемии.")

    @Rule(Indicator(code="RDW_CV", status="above"))
    def rdw_cv_above(self):
        self._add("Повышение RDW-CV: значительный разброс эритроцитов по размеру (анизоцитоз) — встречается при смешанных анемиях, дефиците железа и B12 одновременно.")

    @Rule(Indicator(code="PLT", status="above"))
    def plt_above(self):
        self._add("Тромбоцитоз: повышенное количество тромбоцитов может указывать на воспаление, дефицит железа или реактивный процесс.")

    @Rule(Indicator(code="PLT", status="below"))
    def plt_below(self):
        self._add("Тромбоцитопения: сниженное количество тромбоцитов может свидетельствовать об угнетении костного мозга, аутоиммунных процессах или кровопотере.")

    @Rule(Indicator(code="NEU", status="above"))
    def neu_above(self):
        self._add("Нейтрофилия: повышение нейтрофилов характерно для бактериальных инфекций, воспалительных заболеваний и стресса.")

    @Rule(Indicator(code="NEU", status="below"))
    def neu_below(self):
        self._add("Нейтропения: снижение нейтрофилов встречается при вирусных инфекциях, приёме некоторых препаратов или угнетении кроветворения.")

    @Rule(Indicator(code="LEU", status="above"))
    def leu_above(self):
        self._add("Лимфоцитоз: повышение лимфоцитов наблюдается при вирусных инфекциях (грипп, мононуклеоз) и хронических воспалительных процессах.")

    @Rule(Indicator(code="LEU", status="below"))
    def leu_below(self):
        self._add("Лимфопения: снижение лимфоцитов может быть признаком иммунодефицита или острого стресса.")

    @Rule(Indicator(code="MON", status="above"))
    def mon_above(self):
        self._add("Моноцитоз: повышение моноцитов характерно для хронических инфекций, аутоиммунных заболеваний и периода восстановления после острого воспаления.")

    @Rule(Indicator(code="EOS", status="above"))
    def eos_above(self):
        self._add("Эозинофилия: повышение эозинофилов часто связано с аллергическими реакциями, паразитарными инвазиями или атопическими заболеваниями.")

    @Rule(Indicator(code="BAS", status="above"))
    def bas_above(self):
        self._add("Базофилия: повышение базофилов встречается редко и может указывать на хронические миелопролиферативные заболевания или аллергические состояния.")

    # -----------------------------------------------------------------------
    # Cross-indicator rules (взаимосвязи)
    # -----------------------------------------------------------------------

    @Rule(
        Indicator(code="HGB", status="below"),
        Indicator(code="MCV", status="below"),
        Indicator(code="MCH", status="below"),
    )
    def iron_deficiency_anemia(self):
        self._add("ПАТТЕРН — Железодефицитная анемия: сочетание сниженного гемоглобина, микроцитоза (MCV↓) и гипохромии (MCH↓) является классической картиной железодефицитной анемии. Рекомендуется определение сывороточного железа и ферритина.")

    @Rule(
        Indicator(code="HGB", status="below"),
        Indicator(code="MCV", status="above"),
    )
    def b12_folate_anemia(self):
        self._add("ПАТТЕРН — B12/фолиево-дефицитная анемия: сочетание сниженного гемоглобина и макроцитоза (MCV↑) указывает на возможный дефицит витамина B12 или фолиевой кислоты. Рекомендуется определение уровня B12 и фолата в крови.")

    @Rule(
        Indicator(code="WBC", status="above"),
        Indicator(code="NEU", status="above"),
    )
    def bacterial_infection(self):
        self._add("ПАТТЕРН — Бактериальное воспаление: лейкоцитоз в сочетании с нейтрофилией — типичная картина острой бактериальной инфекции или гнойного воспаления.")

    @Rule(
        Indicator(code="WBC", status="above"),
        Indicator(code="LEU", status="above"),
    )
    def viral_infection(self):
        self._add("ПАТТЕРН — Вирусная инфекция: лейкоцитоз с лимфоцитозом более характерен для вирусных инфекций (ОРВИ, мононуклеоз).")

    @Rule(
        Indicator(code="RBC", status="below"),
        Indicator(code="HGB", status="below"),
        Indicator(code="HCT", status="below"),
    )
    def general_anemia(self):
        self._add("ПАТТЕРН — Анемия: снижение эритроцитов, гемоглобина и гематокрита одновременно подтверждает наличие анемии. Для уточнения типа необходимо оценить морфологические индексы эритроцитов (MCV, MCH, MCHC).")

    @Rule(
        Indicator(code="PLT", status="below"),
        Indicator(code="WBC", status="below"),
        Indicator(code="RBC", status="below"),
    )
    def pancytopenia(self):
        self._add("ПАТТЕРН — Панцитопения: одновременное снижение тромбоцитов, лейкоцитов и эритроцитов требует незамедлительной консультации гематолога для исключения апластической анемии или поражения костного мозга.")

    @Rule(
        Indicator(code="NEU", status="below"),
        Indicator(code="LEU", status="above"),
    )
    def shift_to_lymphocytes(self):
        self._add("ПАТТЕРН — Сдвиг лейкоцитарной формулы влево: нейтропения с лимфоцитозом характерна для вирусных инфекций и ряда хронических заболеваний.")


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

def INDICATORS():
    """Return list of all OAK indicator codes."""
    return [
        "WBC", "RBC", "HGB", "HCT", "MCV", "MCH", "MCHC",
        "RDW_CV", "RDW_SD", "PLT", "MPV", "PDW", "PCT",
        "NEU", "LEU", "MON", "EOS", "BAS",
    ]

def interpret(statuses: "dict[str, str]") -> str:
    """
    statuses: {code: 'norm'|'above'|'below'}
    Returns conclusion text.
    """
    engine = OAKExpert()
    engine.reset()
    for code, status in statuses.items():
        if status in ("above", "below"):
            engine.declare(Indicator(code=code, status=status))
    engine.run()

    if not engine.conclusions:
        return "Все введённые показатели находятся в пределах референсных норм. Отклонений не выявлено."

    return "\n\n".join(engine.conclusions)
