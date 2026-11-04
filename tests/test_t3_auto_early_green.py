"""Auto lane green on its turn, before the near sensor sees the Auto (user 2026-11-04).

Before: the Auto ticket at the head held the junction (every display X) until C1.1 saw the Auto.
Now: lane 1 goes green as soon as it is its turn; the green waits for C1.1 at most
timing.auto_arrive_s (7 s from the green), then ends as before (C1.1 clear + auto_clear_s).
"""
from __future__ import annotations

from t3_sim import Sim, t3_config
from trafficlight.t3 import frames as F
from trafficlight.t3.config import validate


def autos(sim):
    return [t for t in sim.ctrl.queue.for_lane(1) if t.kind == "auto"]


def lane1(sim):
    return next(l for l in sim.ctrl.status(sim.now)["lanes"] if l["id"] == 1)


def test_auto_turn_goes_green_before_the_near_sensor_sees_it():
    sim = Sim()
    sim.ready()
    sim.pulse("C1.2", 0.5)                         # Auto seen far away, junction idle
    sim.until(lambda: sim.shown(1) == F.GO, limit=2.5)   # all-red 1 s + display latency, no C1.1


def test_other_lane_waits_while_the_auto_has_the_green():
    sim = Sim()
    sim.ready()
    sim.pulse("C1.2", 0.5)
    sim.on("C4")
    sim.until(lambda: sim.shown(1) == F.GO, limit=2.5)
    sim.step(3.0)
    assert sim.shown(4) == F.STOP                  # Auto first, one green at a time


def test_auto_green_waits_for_the_near_sensor_then_ends_after_clear():
    sim = Sim()
    sim.ready()
    sim.pulse("C1.2", 0.5)
    sim.until(lambda: sim.shown(1) == F.GO, limit=2.5)
    sim.step(5.0)                                  # longer than auto_clear_s + min green
    assert sim.shown(1) == F.GO                    # still waiting for the Auto to reach C1.1
    sim.on("C1.1")
    sim.step(1.0)
    sim.off("C1.1")
    t = sim.until(lambda: sim.shown(1) != F.GO, limit=10)
    assert 5.1 <= t <= 5.6                         # 1.2 s gap hold + auto_clear_s 4 s + latency


def test_auto_green_ends_after_auto_arrive_s_when_the_near_sensor_never_sees_it():
    sim = Sim()
    sim.ready()
    sim.pulse("C1.2", 0.5)
    sim.until(lambda: sim.shown(1) == F.GO, limit=2.5)
    t = sim.until(lambda: sim.shown(1) != F.GO, limit=12)
    assert 6.8 <= t <= 7.3                         # auto_arrive_s 7 s from the green
    assert any("C1.1 ไม่เห็น" in e["text"] for e in sim.ctrl.events)
    assert lane1(sim)["near_missed"] is True       # web alert until C1.1 sees an Auto again
    sim.pulse("C1.1", 0.5)
    sim.step(0.2)
    assert lane1(sim)["near_missed"] is False


def test_auto_arrive_s_is_a_lane_parameter():
    cfg = t3_config(auto_arrive_s=3.0)
    assert validate(cfg) == []
    sim = Sim(cfg)
    sim.ready()
    sim.pulse("C1.2", 0.5)
    sim.until(lambda: sim.shown(1) == F.GO, limit=2.5)
    t = sim.until(lambda: sim.shown(1) != F.GO, limit=12)
    assert 2.8 <= t <= 3.3
    assert validate(t3_config(auto_arrive_s=0)) != []


def test_auto_ticket_waiting_behind_another_green_still_expires():
    sim = Sim()
    sim.ready()
    sim.on("C2")
    sim.until(lambda: sim.shown(2) == F.GO)
    sim.pulse("C1.2", 0.5)
    assert len(autos(sim)) == 1
    sim.step(7.5)                                  # auto_ticket_expiry_s 7 s, C1.1 never saw it
    assert autos(sim) == []
    assert sim.shown(2) == F.GO                    # the running green is never cut


def test_next_auto_on_the_same_green_waits_auto_arrive_s_from_the_first_clearing():
    sim = Sim()
    sim.ready()
    sim.on("C1.1")
    sim.until(lambda: sim.shown(1) == F.GO, limit=2.5)
    sim.pulse("C1.2", 0.5)                         # next Auto seen far away while lane 1 is green
    sim.off("C1.1")                                # first Auto passed
    sim.step(6.0)                                  # 1.2 s gap hold + 4 s clear done: now waiting for the next one
    assert sim.shown(1) == F.GO
    t = sim.until(lambda: sim.shown(1) != F.GO, limit=15)
    assert 5.5 <= t <= 6.6                         # ended ~7 s after the first Auto cleared (not at ticket expiry)
    assert len([d for _, d in sim.green_log if d == 1]) == 1     # one continuous green


def test_next_auto_arriving_on_the_same_green_keeps_it_until_it_clears():
    sim = Sim()
    sim.ready()
    sim.on("C1.1")
    sim.until(lambda: sim.shown(1) == F.GO, limit=2.5)
    sim.pulse("C1.2", 0.5)
    sim.off("C1.1")
    sim.step(8.0)                                  # first clearing done, next Auto still on its way
    sim.on("C1.1")                                 # next Auto arrives within auto_arrive_s
    sim.step(1.0)
    sim.off("C1.1")
    t = sim.until(lambda: sim.shown(1) != F.GO, limit=10)
    assert 5.1 <= t <= 5.6
    assert len([d for _, d in sim.green_log if d == 1]) == 1


def test_near_sensor_on_an_early_green_is_the_arrival_not_the_next_autos_ticket():
    sim = Sim()
    sim.ready()
    sim.pulse("C1.2", 0.5)
    sim.until(lambda: sim.shown(1) == F.GO, limit=2.5)
    sim.step(3.5)                                  # past auto_far_merge_s
    sim.pulse("C1.2", 0.5)                         # a second Auto seen far away
    assert len(autos(sim)) == 1
    sim.on("C1.1")                                 # the first Auto reaches the stop line
    sim.step(0.5)
    assert len(autos(sim)) == 1                    # the second Auto keeps its own ticket
