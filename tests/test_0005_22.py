from src.svc_0005_22 import Rec_0005_22, Proc_0005_22, report_0005_22
def test_total_0005_22():
    assert Rec_0005_22(1, "a", qty=3, price_cents=100).total() > 0
def test_discount_0005_22():
    r = Rec_0005_22(2, "b", qty=2, price_cents=500)
    assert Proc_0005_22().discount(r, 10) >= 0
def test_report_0005_22():
    recs = [Rec_0005_22(k, str(k), qty=k, price_cents=100) for k in range(1, 5)]
    assert "repo=0005" in report_0005_22(recs)
