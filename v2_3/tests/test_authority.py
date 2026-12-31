import copy,itertools,json,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(HERE))
import authority_gate as g
from authority_source import RECORDS
PHYSICAL=json.loads((HERE.parent/"v2_2"/"records.json").read_text())
def request(options=("a-r1",),mw="1",second=None):
    w={"id":"first","from":"2027-01-01","until":"2027-02-01","it_mw":mw,"options":list(options)}
    return {"as_of":"2026-12-31","workloads":[w]+([{"id":"second","from":w["from"],"until":w["until"],"it_mw":"1","options":list(second)}] if second else [])}
class AuthorityTests(unittest.TestCase):
    def setUp(self):self.rights=copy.deepcopy(RECORDS);self.phys=copy.deepcopy(PHYSICAL)
    def solve(self,q):return g.solve(self.phys,self.rights,q)
    def test_individual_physical_pass_authority_hold(self):
        self.assertEqual(g.phys.solve(self.phys,request())["status"],"REVIEW");self.assertEqual(self.solve(request())["status"],"HOLD")
    def test_verified_alternative(self):
        result=self.solve(request(("a-r1","c-r1")));self.assertEqual(result["status"],"REVIEW");self.assertEqual(result["assignment"],{"first":"c-r1"});self.assertEqual(result["allocation"]["pool_usage"][0]["facility_mw_available"],"7/5")
    def test_uncertain_joint(self):self.assertEqual(self.solve(request(("a-r1","c-r1"),second=("b-r1","c-r1")))["status"],"HOLD")
    def test_shared_physical_reject(self):self.assertEqual(self.solve(request(("a-r1",),second=("b-r1",)))["status"],"REJECT")
    def test_west_shared_reject(self):self.assertEqual(self.solve(request(("c-r1",),second=("c-r1",)))["status"],"REJECT")
    def test_firm_boundary(self):
        self.rights["west-utility"]["firm_mw"]="1.65"
        self.assertEqual(self.solve(request(("c-r1",),"1"))["status"],"REVIEW")
        self.assertEqual(self.solve(request(("c-r1",),"1.000001"))["status"],"REJECT")
    def test_planned_interruptible_does_not_increase_firm(self):
        self.rights["west-utility"].update(firm_mw="1.64",planned_mw="90000",interruptible_mw="90000")
        self.assertEqual(self.solve(request(("c-r1",)))["status"],"REJECT")
    def test_denied_assignment(self):
        self.rights["west-utility"]["assignment"]="denied";self.assertEqual(self.solve(request(("c-r1",)))["status"],"REJECT")
    def test_stale_rights(self):
        self.rights["west-utility"]["expires"]="2026-12-31";self.assertEqual(self.solve(request(("c-r1",)))["status"],"HOLD")
    def test_missing_rights(self):
        self.rights.pop("west-control");self.assertEqual(self.solve(request(("c-r1",)))["status"],"HOLD")
    def test_wrong_pool(self):
        self.rights["west-control"]["pool"]="east";self.assertEqual(self.solve(request(("c-r1",)))["status"],"HOLD")
    def test_rights_window_hole(self):
        self.rights["west-land"]["until"]="2027-01-31";self.assertEqual(self.solve(request(("c-r1",)))["status"],"HOLD")
    def test_holder_conflict(self):
        self.rights["west-utility"]["holder"]="other-owner";self.assertEqual(self.solve(request(("c-r1",)))["status"],"HOLD")
    def test_zero_headroom_known(self):
        self.rights["west-utility"]["firm_mw"]="0.4";self.assertEqual(self.solve(request(("c-r1",)))["status"],"REJECT")
    def test_bad_enum(self):
        self.rights["west-land"]["tenure"]=True;self.assertEqual(self.solve(request(("c-r1",)))["status"],"HOLD")
    def test_independent_truth_table(self):
        keys=(("west-land","tenure"),("west-land","occupancy"),("west-utility","assignment"),("west-control","permit"))
        for combo in itertools.product(("verified","pending","denied"),repeat=len(keys)):
            with self.subTest(combo=combo):
                for (k,f),v in zip(keys,combo):self.rights[k][f]=v
                expected="REJECT" if "denied" in combo else "HOLD" if "pending" in combo else "REVIEW"
                self.assertEqual(self.solve(request(("c-r1",)))["status"],expected)
    def test_rehashed_wrong_decision(self):
        fake={"schema":"test","decision":{"status":"REVIEW"},"proof_status":"RECORD_AND_REPLAY_VERIFIED"}
        fake["decision_digest"]=g.gate.exact_digest(fake);ref=copy.deepcopy(fake);ref["decision"]={"status":"HOLD"};ref["decision_digest"]=g.gate.exact_digest(ref)
        self.assertEqual(g.gate.judge(fake,ref)["verdict"],"REJECT")
if __name__=="__main__":unittest.main()
