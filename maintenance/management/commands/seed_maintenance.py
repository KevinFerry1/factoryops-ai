from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from maintenance.models import Machine, MaintenanceEvent

MACHINES = {
    "M-204": "Packaging conveyor drive motor",
    "M-305": "Case sealer drive motor",
    "M-410": "Transfer conveyor gearbox",
    "M-520": "Carton erector pneumatic manifold",
    "M-630": "Label applicator drive",
}

EVENTS = [
    {
        "record_id": "ME-001",
        "equipment_id": "M-204",
        "occurred_on": date(2026, 12, 2),
        "fault": "overheating",
        "observations": (
            "The motor casing reached 92 C after 20 minutes of operation. "
            "Dust covered the ventilation grille. No current readings were recorded."
        ),
        "checks_performed": "Measured the casing temperature and inspected the ventilation grille.",
    },
    {
        "record_id": "ME-002",
        "equipment_id": "M-204",
        "occurred_on": date(2026, 12, 5),
        "fault": "overheating",
        "observations": (
            "The casing reached 89 C midway through the shift. The grille was clear and "
            "the cooling fan spun freely when inspected."
        ),
        "checks_performed": "Measured casing temperature and inspected the grille and cooling fan.",
    },
    {
        "record_id": "ME-003",
        "equipment_id": "M-204",
        "occurred_on": date(2026, 12, 8),
        "fault": "overheating",
        "observations": (
            "Overheat warning recurred during a full-load run. Current was 7.2 A against "
            "a 6.0 A nameplate rating. The unloaded current was not recorded."
        ),
        "checks_performed": "Measured loaded motor current and compared it with the nameplate rating.",
    },
    {
        "record_id": "ME-004",
        "equipment_id": "M-305",
        "occurred_on": date(2026, 12, 7),
        "fault": "overheating",
        "observations": "The case sealer drive reported an overtemperature alarm during warmup.",
        "checks_performed": "Read the drive alarm log and inspected the cabinet filter.",
    },
    {
        "record_id": "ME-005",
        "equipment_id": "M-305",
        "occurred_on": date(2026, 12, 6),
        "fault": "overheating",
        "observations": "The pressure valve reported an overtemperature alarm.",
        "checks_performed": "Read the pressure log and inspected the valve.",
    },
    {
        "record_id": "ME-006", "equipment_id": "M-410", "occurred_on": date(2026, 11, 14),
        "fault": "vibration",
        "observations": "The gearbox vibrated when loaded. The unloaded run was smooth.",
        "checks_performed": "Compared loaded and unloaded vibration readings at the gearbox housing.",
    },
    {
        "record_id": "ME-007", "equipment_id": "M-410", "occurred_on": date(2026, 11, 18),
        "fault": "vibration",
        "observations": "The vibration returned on the same shift. One mounting bolt backed out.",
        "checks_performed": "Inspected mounting bolts and noted which marks had shifted.",
    },
    {
        "record_id": "ME-008", "equipment_id": "M-410", "occurred_on": date(2026, 11, 22),
        "fault": "oil seepage",
        "observations": "A small oil film was visible by the output seal. The sight glass stayed in range.",
        "checks_performed": "Located the seepage and checked the oil level with the conveyor stopped.",
    },
    {
        "record_id": "ME-009", "equipment_id": "M-410", "occurred_on": date(2026, 11, 27),
        "fault": "vibration",
        "observations": "Vibration peaked as cases crossed the transfer. The mounting bolts were in place.",
        "checks_performed": "Checked bolt witness marks and recorded vibration during transfers.",
    },
    {
        "record_id": "ME-010", "equipment_id": "M-410", "occurred_on": date(2026, 12, 1),
        "fault": "vibration",
        "observations": "Vibration was higher on the output side. The previous baseline was unavailable.",
        "checks_performed": "Measured vibration at both bearings and looked for earlier baseline readings.",
    },
    {
        "record_id": "ME-011", "equipment_id": "M-410", "occurred_on": date(2026, 12, 6),
        "fault": "vibration",
        "observations": "The coupling insert showed wear. An unloaded run still felt smooth.",
        "checks_performed": "Inspected the coupling while stopped and observed an unloaded test run.",
    },
    {
        "record_id": "ME-012", "equipment_id": "M-520", "occurred_on": date(2026, 11, 15),
        "fault": "low air pressure",
        "observations": "The manifold gauge dipped when both folding cylinders cycled.",
        "checks_performed": "Watched the inlet and manifold gauges through the fold cycle.",
    },
    {
        "record_id": "ME-013", "equipment_id": "M-520", "occurred_on": date(2026, 11, 20),
        "fault": "slow cylinder",
        "observations": "The left folding cylinder returned late. The right side cycled on time.",
        "checks_performed": "Timed the return strokes and inspected the left cylinder's line for kinks.",
    },
    {
        "record_id": "ME-014", "equipment_id": "M-520", "occurred_on": date(2026, 11, 24),
        "fault": "low air pressure",
        "observations": "Pressure dropped at the manifold during cycling. The upstream gauge held steady.",
        "checks_performed": "Compared gauges during operation and checked the filter indicator.",
    },
    {
        "record_id": "ME-015", "equipment_id": "M-520", "occurred_on": date(2026, 11, 29),
        "fault": "air leak",
        "observations": "A hiss was audible near a push-to-connect fitting during idle.",
        "checks_performed": "Located the hiss and checked the fitting with approved leak-detection solution.",
    },
    {
        "record_id": "ME-016", "equipment_id": "M-520", "occurred_on": date(2026, 12, 3),
        "fault": "low air pressure",
        "observations": "Pressure dipped after the line restarted. The gauge recovered during idle.",
        "checks_performed": "Recorded manifold pressure during restart and after the idle period.",
    },
    {
        "record_id": "ME-017", "equipment_id": "M-520", "occurred_on": date(2026, 12, 8),
        "fault": "slow cylinder",
        "observations": "The left cylinder lagged after several quick cycles. Current flow data were unavailable.",
        "checks_performed": "Timed the left cylinder, reviewed the last pressure log, and noted missing flow data.",
    },
    {
        "record_id": "ME-018", "equipment_id": "M-630", "occurred_on": date(2026, 11, 13),
        "fault": "label drift",
        "observations": "The first labels after a roll change landed past the registration mark.",
        "checks_performed": "Inspected the roll guides and checked the placement of the first ten labels.",
    },
    {
        "record_id": "ME-019", "equipment_id": "M-630", "occurred_on": date(2026, 11, 17),
        "fault": "label drift",
        "observations": "A fresh roll walked sideways against the outer guide during startup.",
        "checks_performed": "Checked roll centering and observed the web path at low speed.",
    },
    {
        "record_id": "ME-020", "equipment_id": "M-630", "occurred_on": date(2026, 11, 21),
        "fault": "sensor dropout",
        "observations": "The registration sensor missed two marks on glossy stock during a sample run.",
        "checks_performed": "Counted sensor transitions on glossy and standard stock.",
    },
    {
        "record_id": "ME-021", "equipment_id": "M-630", "occurred_on": date(2026, 11, 25),
        "fault": "label drift",
        "observations": "Placement shifted after a speed change. The marks aligned during a steady low-speed run.",
        "checks_performed": "Compared placement before and after the speed change and reviewed encoder counts.",
    },
    {
        "record_id": "ME-022", "equipment_id": "M-630", "occurred_on": date(2026, 11, 30),
        "fault": "sensor dropout",
        "observations": "Adhesive residue was visible on the sensor window. Several marks went undetected.",
        "checks_performed": "Inspected the sensor window and compared detection counts with label counts.",
    },
    {
        "record_id": "ME-023", "equipment_id": "M-630", "occurred_on": date(2026, 12, 4),
        "fault": "label drift",
        "observations": "Drift returned after a roll change. The encoder count per label was stable.",
        "checks_performed": "Checked encoder counts and measured the difference between intended and actual placement.",
    },
    {
        "record_id": "ME-024", "equipment_id": "M-630", "occurred_on": date(2026, 12, 7),
        "fault": "label drift",
        "observations": "Labels landed early while the new roll was full. No tension measurement was taken.",
        "checks_performed": "Logged placement on the full roll and checked the side guides for play.",
    },
]


class Command(BaseCommand):
    help = "Load the synthetic equipment and maintenance events."

    @transaction.atomic
    def handle(self, *args, **options):
        machines = {}
        for equipment_id, name in MACHINES.items():
            machines[equipment_id], _ = Machine.objects.update_or_create(
                equipment_id=equipment_id, defaults={"name": name}
            )

        for event in EVENTS:
            fields = event.copy()
            record_id = fields.pop("record_id")
            fields["machine"] = machines[fields.pop("equipment_id")]
            MaintenanceEvent.objects.update_or_create(record_id=record_id, defaults=fields)

        self.stdout.write(f"Loaded {len(MACHINES)} synthetic machines and {len(EVENTS)} events.")
