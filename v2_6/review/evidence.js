window.PASSPORT_EVIDENCE = {
  "adversarial": [
    {
      "case": "budget-gap",
      "claim_digest": "fe2306ab7b57d573c1ad7c7f581fad992ff1886b3d725efab7e4003f3bd77074",
      "first_decision_difference": "/decision/assignment",
      "id": "false-cheap-approval",
      "path": "../../v2_5/examples/false-cheap-approval.json",
      "recorded_verdict": "REJECT",
      "reference_digest": "3bdcd94e8d3f214bf60d7d3e1e435bd0908ed3248dde582627ec5d39a20ca0e9",
      "title": "Cheaper pending-rights option falsely approved"
    },
    {
      "case": "shared-daily-fee",
      "claim_digest": "3f24a09e859650a3722c3064b2ee3ebce55654e53dfca8723e3e8b8898f0b6a5",
      "first_decision_difference": "/decision/conditional_priced_option/charges_by_offer/c-r1/active_days",
      "id": "false-double-counted-days",
      "path": "../../v2_5/examples/false-double-counted-days.json",
      "recorded_verdict": "REJECT",
      "reference_digest": "944913b1b1c71659ce860cd7d13adae9a1e15f200e1ecfbf6d8dc1df0256b0ef",
      "title": "Shared active-day fee counterfactual double-counted"
    }
  ],
  "cases": [
    {
      "decision": {
        "assignment": null,
        "budget_usd": "18000",
        "combinations_checked": 3,
        "conditional_priced_option": {
          "assignment": {
            "solo": "b-r1"
          },
          "charges_by_offer": {
            "b-r1": {
              "activation_usd": "0",
              "active_day_fees_usd": "0",
              "active_days": 10,
              "energy_usd": "10800",
              "total_usd": "10800"
            }
          },
          "total_usd": "10800"
        },
        "physically_and_conditionally_rights_feasible": 3,
        "reason": "PRICE_OR_RIGHTS_UNRESOLVED_WITHIN_BUDGET",
        "status": "HOLD",
        "unknown_price_assignments": 0,
        "verified_price_and_rights": {
          "assignment": {
            "solo": "c-r1"
          },
          "charges_by_offer": {
            "c-r1": {
              "activation_usd": "1000",
              "active_day_fees_usd": "5000",
              "active_days": 10,
              "energy_usd": "13200",
              "total_usd": "19200"
            }
          },
          "total_usd": "19200"
        }
      },
      "decision_path": "../../v2_5/examples/budget-gap-decision.json",
      "digest": "3bdcd94e8d3f214bf60d7d3e1e435bd0908ed3248dde582627ec5d39a20ca0e9",
      "id": "budget-gap",
      "proof_count": 15,
      "request": {
        "as_of": "2026-12-31",
        "max_total_usd": "18000",
        "workloads": [
          {
            "from": "2027-01-01",
            "id": "solo",
            "it_mw": "1",
            "options": [
              "a-r1",
              "b-r1",
              "c-r1"
            ],
            "until": "2027-01-11"
          }
        ]
      },
      "request_path": "../../v2_5/examples/budget-gap-request.json",
      "summary": "Physical capacity fits, but a documented cash commitment exceeds the independent budget.",
      "title": "Budget gap"
    },
    {
      "decision": {
        "assignment": {
          "solo": "c-r1"
        },
        "budget_usd": "20000",
        "combinations_checked": 3,
        "conditional_priced_option": {
          "assignment": {
            "solo": "b-r1"
          },
          "charges_by_offer": {
            "b-r1": {
              "activation_usd": "0",
              "active_day_fees_usd": "0",
              "active_days": 10,
              "energy_usd": "10800",
              "total_usd": "10800"
            }
          },
          "total_usd": "10800"
        },
        "physically_and_conditionally_rights_feasible": 3,
        "reason": "VERIFIED_RIGHTS_AND_PRICE_WITHIN_BUDGET",
        "status": "REVIEW",
        "unknown_price_assignments": 0,
        "verified_price_and_rights": {
          "assignment": {
            "solo": "c-r1"
          },
          "charges_by_offer": {
            "c-r1": {
              "activation_usd": "1000",
              "active_day_fees_usd": "5000",
              "active_days": 10,
              "energy_usd": "13200",
              "total_usd": "19200"
            }
          },
          "total_usd": "19200"
        }
      },
      "decision_path": "../../v2_5/examples/verified-under-budget-decision.json",
      "digest": "4c5086c7d7be72b83672c4c635220de545aff246ec329e2ea52e8951ed040f14",
      "id": "verified-under-budget",
      "proof_count": 15,
      "request": {
        "as_of": "2026-12-31",
        "max_total_usd": "20000",
        "workloads": [
          {
            "from": "2027-01-01",
            "id": "solo",
            "it_mw": "1",
            "options": [
              "a-r1",
              "b-r1",
              "c-r1"
            ],
            "until": "2027-01-11"
          }
        ]
      },
      "request_path": "../../v2_5/examples/verified-under-budget-request.json",
      "summary": "Verified rights and modeled cash fit; a lower conditional price is not approval.",
      "title": "Affordable verified option"
    },
    {
      "decision": {
        "assignment": null,
        "budget_usd": "10000",
        "combinations_checked": 3,
        "conditional_priced_option": {
          "assignment": {
            "solo": "b-r1"
          },
          "charges_by_offer": {
            "b-r1": {
              "activation_usd": "0",
              "active_day_fees_usd": "0",
              "active_days": 10,
              "energy_usd": "10800",
              "total_usd": "10800"
            }
          },
          "total_usd": "10800"
        },
        "physically_and_conditionally_rights_feasible": 3,
        "reason": "NO_POSSIBLE_ASSIGNMENT_WITHIN_BUDGET",
        "status": "REJECT",
        "unknown_price_assignments": 0,
        "verified_price_and_rights": {
          "assignment": {
            "solo": "c-r1"
          },
          "charges_by_offer": {
            "c-r1": {
              "activation_usd": "1000",
              "active_day_fees_usd": "5000",
              "active_days": 10,
              "energy_usd": "13200",
              "total_usd": "19200"
            }
          },
          "total_usd": "19200"
        }
      },
      "decision_path": "../../v2_5/examples/all-over-budget-decision.json",
      "digest": "ab96ac9541be68e571ddddfe27bfab063742399a40a74a01eed7eea2f0d6ec22",
      "id": "all-over-budget",
      "proof_count": 15,
      "request": {
        "as_of": "2026-12-31",
        "max_total_usd": "10000",
        "workloads": [
          {
            "from": "2027-01-01",
            "id": "solo",
            "it_mw": "1",
            "options": [
              "a-r1",
              "b-r1",
              "c-r1"
            ],
            "until": "2027-01-11"
          }
        ]
      },
      "request_path": "../../v2_5/examples/all-over-budget-request.json",
      "summary": "Even the best documented conditional price is over the independent budget.",
      "title": "No affordable option"
    },
    {
      "decision": {
        "assignment": null,
        "budget_usd": "20000",
        "combinations_checked": 1,
        "conditional_priced_option": {
          "assignment": {
            "solo": "a-r1"
          },
          "charges_by_offer": {
            "a-r1": {
              "activation_usd": "8000",
              "active_day_fees_usd": "0",
              "active_days": 10,
              "energy_usd": "10560",
              "total_usd": "18560"
            }
          },
          "total_usd": "18560"
        },
        "physically_and_conditionally_rights_feasible": 1,
        "reason": "PRICE_OR_RIGHTS_UNRESOLVED_WITHIN_BUDGET",
        "status": "HOLD",
        "unknown_price_assignments": 0,
        "verified_price_and_rights": null
      },
      "decision_path": "../../v2_5/examples/facility-meter-decision.json",
      "digest": "8edd1c46a1a61a5221f7b41de6de98441113eb7ea584c5f6a8ba4bbbed7198fe",
      "id": "facility-meter",
      "proof_count": 15,
      "request": {
        "as_of": "2026-12-31",
        "max_total_usd": "20000",
        "workloads": [
          {
            "from": "2027-01-01",
            "id": "solo",
            "it_mw": "1",
            "options": [
              "a-r1"
            ],
            "until": "2027-01-11"
          }
        ]
      },
      "request_path": "../../v2_5/examples/facility-meter-request.json",
      "summary": "Facility billed energy includes PUE; the price alone does not establish authority.",
      "title": "Meter boundary"
    },
    {
      "decision": {
        "assignment": {
          "one": "c-r1",
          "two": "c-r1"
        },
        "budget_usd": "20000",
        "combinations_checked": 1,
        "conditional_priced_option": {
          "assignment": {
            "one": "c-r1",
            "two": "c-r1"
          },
          "charges_by_offer": {
            "c-r1": {
              "activation_usd": "1000",
              "active_day_fees_usd": "7500",
              "active_days": 15,
              "energy_usd": "10560",
              "total_usd": "19060"
            }
          },
          "total_usd": "19060"
        },
        "physically_and_conditionally_rights_feasible": 1,
        "reason": "VERIFIED_RIGHTS_AND_PRICE_WITHIN_BUDGET",
        "status": "REVIEW",
        "unknown_price_assignments": 0,
        "verified_price_and_rights": {
          "assignment": {
            "one": "c-r1",
            "two": "c-r1"
          },
          "charges_by_offer": {
            "c-r1": {
              "activation_usd": "1000",
              "active_day_fees_usd": "7500",
              "active_days": 15,
              "energy_usd": "10560",
              "total_usd": "19060"
            }
          },
          "total_usd": "19060"
        }
      },
      "decision_path": "../../v2_5/examples/shared-daily-fee-decision.json",
      "digest": "944913b1b1c71659ce860cd7d13adae9a1e15f200e1ecfbf6d8dc1df0256b0ef",
      "id": "shared-daily-fee",
      "proof_count": 15,
      "request": {
        "as_of": "2026-12-31",
        "max_total_usd": "20000",
        "workloads": [
          {
            "from": "2027-01-01",
            "id": "one",
            "it_mw": "0.4",
            "options": [
              "c-r1"
            ],
            "until": "2027-01-11"
          },
          {
            "from": "2027-01-06",
            "id": "two",
            "it_mw": "0.4",
            "options": [
              "c-r1"
            ],
            "until": "2027-01-16"
          }
        ]
      },
      "request_path": "../../v2_5/examples/shared-daily-fee-request.json",
      "summary": "Two overlapping workloads occupy 15 distinct days, not 20.",
      "title": "Shared fees"
    }
  ],
  "receipts": {
    "authority/east-control": {
      "cite_path": "../../v2_3/artifacts/east-control.cite.json",
      "image_sha256": "7ed1d04e73c1df92b457f826dac95352323ed0e98207db4e642fd645af027546",
      "kind": "authority",
      "object_id": "sha256-f34b9dac3ab89a7a697497978956f28d2e158c93aa76a1614e5eb67d59158f79",
      "pack": "v2_3",
      "receipt_id": "qr_82fcf784a6504430be27ad76",
      "receipt_path": "../../v2_3/artifacts/east-control.receipt.json",
      "receipt_sha256": "22c72f5dbbf934a80b9dff0b0d1b3d2b391c30f05ace03e933cdd06aae41da64",
      "slug": "east-control",
      "state_root": "sha256-e29f49047c87791bc79b33e8fadaa8e609218f380786894e0c093a3fa687d049",
      "verify_path": "../../v2_3/artifacts/east-control.verify.json"
    },
    "authority/east-land": {
      "cite_path": "../../v2_3/artifacts/east-land.cite.json",
      "image_sha256": "7ed1d04e73c1df92b457f826dac95352323ed0e98207db4e642fd645af027546",
      "kind": "authority",
      "object_id": "sha256-006a928bf15435c4cc26c11a02806cbf27d1aa472f9a661e1cbc8fcd0fc0b297",
      "pack": "v2_3",
      "receipt_id": "qr_7b0932b8cddf4f6dbb3dcb5b",
      "receipt_path": "../../v2_3/artifacts/east-land.receipt.json",
      "receipt_sha256": "b6efbe2d00a1d7e133d25e51dcd51a54c3e3e9b374292af5103a2cee6a6e8dfd",
      "slug": "east-land",
      "state_root": "sha256-e29f49047c87791bc79b33e8fadaa8e609218f380786894e0c093a3fa687d049",
      "verify_path": "../../v2_3/artifacts/east-land.verify.json"
    },
    "authority/east-utility": {
      "cite_path": "../../v2_3/artifacts/east-utility.cite.json",
      "image_sha256": "7ed1d04e73c1df92b457f826dac95352323ed0e98207db4e642fd645af027546",
      "kind": "authority",
      "object_id": "sha256-ac5c38f21c1538aa3a94870771fd25d870efe5072cd4a7bb7ee782f590a924a6",
      "pack": "v2_3",
      "receipt_id": "qr_ba9e63e033234475a1e9219c",
      "receipt_path": "../../v2_3/artifacts/east-utility.receipt.json",
      "receipt_sha256": "1c5d9ce245a9f0e367de276da3f0672bda45289e1688db19cca940f9e909a5c7",
      "slug": "east-utility",
      "state_root": "sha256-e29f49047c87791bc79b33e8fadaa8e609218f380786894e0c093a3fa687d049",
      "verify_path": "../../v2_3/artifacts/east-utility.verify.json"
    },
    "authority/west-control": {
      "cite_path": "../../v2_3/artifacts/west-control.cite.json",
      "image_sha256": "7ed1d04e73c1df92b457f826dac95352323ed0e98207db4e642fd645af027546",
      "kind": "authority",
      "object_id": "sha256-19e30e6313555e65be11263881e45aeaccc38dfb15db40e00fcd4253c7a7a5b1",
      "pack": "v2_3",
      "receipt_id": "qr_8b4c0d1d5b604f28b49119ce",
      "receipt_path": "../../v2_3/artifacts/west-control.receipt.json",
      "receipt_sha256": "d8f8013aed7424493ddc91c9b758eb673a510f0a18dfa5f2d6e2bb76edf4eca9",
      "slug": "west-control",
      "state_root": "sha256-e29f49047c87791bc79b33e8fadaa8e609218f380786894e0c093a3fa687d049",
      "verify_path": "../../v2_3/artifacts/west-control.verify.json"
    },
    "authority/west-land": {
      "cite_path": "../../v2_3/artifacts/west-land.cite.json",
      "image_sha256": "7ed1d04e73c1df92b457f826dac95352323ed0e98207db4e642fd645af027546",
      "kind": "authority",
      "object_id": "sha256-2babde857f31b5a5287919bd69975359a474c86024ecfa7a4bd7f0f1c43ca8c9",
      "pack": "v2_3",
      "receipt_id": "qr_b938a86b889c4660b6f1d2f3",
      "receipt_path": "../../v2_3/artifacts/west-land.receipt.json",
      "receipt_sha256": "cbfdb12e0aa1f9c95ba490bb374a040c4582d832fe2f9fa3ee96ab2eae4751eb",
      "slug": "west-land",
      "state_root": "sha256-e29f49047c87791bc79b33e8fadaa8e609218f380786894e0c093a3fa687d049",
      "verify_path": "../../v2_3/artifacts/west-land.verify.json"
    },
    "authority/west-utility": {
      "cite_path": "../../v2_3/artifacts/west-utility.cite.json",
      "image_sha256": "7ed1d04e73c1df92b457f826dac95352323ed0e98207db4e642fd645af027546",
      "kind": "authority",
      "object_id": "sha256-031dfe8d6ad76daa007766339bf8eb81f4bafdb1f1b63fca046c85699c11b10f",
      "pack": "v2_3",
      "receipt_id": "qr_38968f9cb36449529bf42eb8",
      "receipt_path": "../../v2_3/artifacts/west-utility.receipt.json",
      "receipt_sha256": "d469ea89e53e0bc6da86daf683fdd3369e43f9db68b7a5795689bc02660c02b3",
      "slug": "west-utility",
      "state_root": "sha256-e29f49047c87791bc79b33e8fadaa8e609218f380786894e0c093a3fa687d049",
      "verify_path": "../../v2_3/artifacts/west-utility.verify.json"
    },
    "capacity/a-r1": {
      "cite_path": "../../v2_2/artifacts/a-r1.cite.json",
      "image_sha256": "8a2d0905ae7ab1808854ffab6a63d7fc4cc64b51926110dc6714d8f4ab7544fd",
      "kind": "capacity",
      "object_id": "sha256-94ad0d26c4ff8808b0510ac0437fcf6096e0a0ccd3a95451e5c3b4f792ea060a",
      "pack": "v2_2",
      "receipt_id": "qr_a40084c6f19a4bb4939b4b62",
      "receipt_path": "../../v2_2/artifacts/a-r1.receipt.json",
      "receipt_sha256": "c25fd9b910100d00208a2628c238991811a4d8fbd4541bf2aa4989081449959f",
      "slug": "a-r1",
      "state_root": "sha256-84fd4b6dded8320fcf737a2bfd9027202cb2385611cd9f70d2d71c522d6dbd5d",
      "verify_path": "../../v2_2/artifacts/a-r1.verify.json"
    },
    "capacity/b-r1": {
      "cite_path": "../../v2_2/artifacts/b-r1.cite.json",
      "image_sha256": "8a2d0905ae7ab1808854ffab6a63d7fc4cc64b51926110dc6714d8f4ab7544fd",
      "kind": "capacity",
      "object_id": "sha256-d0a7139334ec1169db428565fb3b4e7f8d2516708808a38d989bd646f9fc02b0",
      "pack": "v2_2",
      "receipt_id": "qr_f894b67556294c789d28bd44",
      "receipt_path": "../../v2_2/artifacts/b-r1.receipt.json",
      "receipt_sha256": "2e93a1c16d8656eae827c307fecd9fcf78fe5681168b7574e5322f92b0e45dcc",
      "slug": "b-r1",
      "state_root": "sha256-84fd4b6dded8320fcf737a2bfd9027202cb2385611cd9f70d2d71c522d6dbd5d",
      "verify_path": "../../v2_2/artifacts/b-r1.verify.json"
    },
    "capacity/c-r1": {
      "cite_path": "../../v2_2/artifacts/c-r1.cite.json",
      "image_sha256": "8a2d0905ae7ab1808854ffab6a63d7fc4cc64b51926110dc6714d8f4ab7544fd",
      "kind": "capacity",
      "object_id": "sha256-80cc7be904a546696f4529cc1439e0a012f5b4113a8833ba882aa2e03c22279b",
      "pack": "v2_2",
      "receipt_id": "qr_90534111013140b9b1619011",
      "receipt_path": "../../v2_2/artifacts/c-r1.receipt.json",
      "receipt_sha256": "63deaaf9acfa2dba8d83abeeaae3eadb9af2a1624e7a44eadccecf1e617902d4",
      "slug": "c-r1",
      "state_root": "sha256-84fd4b6dded8320fcf737a2bfd9027202cb2385611cd9f70d2d71c522d6dbd5d",
      "verify_path": "../../v2_2/artifacts/c-r1.verify.json"
    },
    "capacity/east": {
      "cite_path": "../../v2_2/artifacts/east.cite.json",
      "image_sha256": "8a2d0905ae7ab1808854ffab6a63d7fc4cc64b51926110dc6714d8f4ab7544fd",
      "kind": "capacity",
      "object_id": "sha256-dc9879c435dd3bd655c1beb82d1192d8e55282af77e78c39bd91756b7a8d6354",
      "pack": "v2_2",
      "receipt_id": "qr_fe4cff8880294937816d95c9",
      "receipt_path": "../../v2_2/artifacts/east.receipt.json",
      "receipt_sha256": "0b4a2d36bfbf40d22d8cddb52010b10d9e63df451ea4bdd6700b32159d767028",
      "slug": "east",
      "state_root": "sha256-84fd4b6dded8320fcf737a2bfd9027202cb2385611cd9f70d2d71c522d6dbd5d",
      "verify_path": "../../v2_2/artifacts/east.verify.json"
    },
    "capacity/registry": {
      "cite_path": "../../v2_2/artifacts/registry.cite.json",
      "image_sha256": "8a2d0905ae7ab1808854ffab6a63d7fc4cc64b51926110dc6714d8f4ab7544fd",
      "kind": "capacity",
      "object_id": "sha256-12dae5f0417a27b074f4ba99189979e4c545c2a47c32b83b90dab173598aed5a",
      "pack": "v2_2",
      "receipt_id": "qr_303f24d0ec404ba4a5eb2634",
      "receipt_path": "../../v2_2/artifacts/registry.receipt.json",
      "receipt_sha256": "3650a767c27250d6a0c85e207a15913e1bc317e5ef82d4df8b39bd1615c8966b",
      "slug": "registry",
      "state_root": "sha256-84fd4b6dded8320fcf737a2bfd9027202cb2385611cd9f70d2d71c522d6dbd5d",
      "verify_path": "../../v2_2/artifacts/registry.verify.json"
    },
    "capacity/west": {
      "cite_path": "../../v2_2/artifacts/west.cite.json",
      "image_sha256": "8a2d0905ae7ab1808854ffab6a63d7fc4cc64b51926110dc6714d8f4ab7544fd",
      "kind": "capacity",
      "object_id": "sha256-d146c33c55e0b574d282a6e23b37503c1124b08e4f4b2c48b7b97af2ee0d7f85",
      "pack": "v2_2",
      "receipt_id": "qr_ccf1e5be4ef7473fa7ce66c7",
      "receipt_path": "../../v2_2/artifacts/west.receipt.json",
      "receipt_sha256": "fb5cc77c9001964a0f017a220b29f99fb63e404f179f55099800a347786dcf17",
      "slug": "west",
      "state_root": "sha256-84fd4b6dded8320fcf737a2bfd9027202cb2385611cd9f70d2d71c522d6dbd5d",
      "verify_path": "../../v2_2/artifacts/west.verify.json"
    },
    "commercial_schedule/a-r1-price": {
      "cite_path": "../../v2_5/artifacts/a-r1-price.cite.json",
      "image_sha256": "571dc87a64401f191433b140a292b88726230e71984f1ac673764353c016c09d",
      "kind": "commercial_schedule",
      "object_id": "sha256-be102a162a108e5522ae61589c45c388124e2dca906adbb637bad3517f68975c",
      "pack": "v2_5",
      "receipt_id": "qr_5f866811f34d428c93bdc611",
      "receipt_path": "../../v2_5/artifacts/a-r1-price.receipt.json",
      "receipt_sha256": "52aa4d2a1478a368cfe5e68cbe361438463f80ea82ef156e9f7af5dae1e738a1",
      "slug": "a-r1-price",
      "state_root": "sha256-a9b47392811ef0a272369e5e5e650c21ac75c497f0609b9745590526d7bb2de6",
      "verify_path": "../../v2_5/artifacts/a-r1-price.verify.json"
    },
    "commercial_schedule/b-r1-price": {
      "cite_path": "../../v2_5/artifacts/b-r1-price.cite.json",
      "image_sha256": "571dc87a64401f191433b140a292b88726230e71984f1ac673764353c016c09d",
      "kind": "commercial_schedule",
      "object_id": "sha256-b3b6c8116dc2be95d7ec9e9bc5ab353f6618fdbc88bb288e05a1e6b65016b6da",
      "pack": "v2_5",
      "receipt_id": "qr_4b084d018cc2461da843083e",
      "receipt_path": "../../v2_5/artifacts/b-r1-price.receipt.json",
      "receipt_sha256": "cd472c544638ee3836af9e0836db2ad7b3e24d6f1f735d17296b98482d341e2b",
      "slug": "b-r1-price",
      "state_root": "sha256-a9b47392811ef0a272369e5e5e650c21ac75c497f0609b9745590526d7bb2de6",
      "verify_path": "../../v2_5/artifacts/b-r1-price.verify.json"
    },
    "commercial_schedule/c-r1-price": {
      "cite_path": "../../v2_5/artifacts/c-r1-price.cite.json",
      "image_sha256": "571dc87a64401f191433b140a292b88726230e71984f1ac673764353c016c09d",
      "kind": "commercial_schedule",
      "object_id": "sha256-278636fd956e7b11c43a1925447b306514e8c8efb42734406a218beafcea6d25",
      "pack": "v2_5",
      "receipt_id": "qr_23471b9119b8486f83db06b0",
      "receipt_path": "../../v2_5/artifacts/c-r1-price.receipt.json",
      "receipt_sha256": "1cd7fbd08fff5cb9b919a8d4d2b3057a9f0104eec59da498a028e25f2f546f0a",
      "slug": "c-r1-price",
      "state_root": "sha256-a9b47392811ef0a272369e5e5e650c21ac75c497f0609b9745590526d7bb2de6",
      "verify_path": "../../v2_5/artifacts/c-r1-price.verify.json"
    }
  },
  "release_manifests": [
    {
      "files_checked": 62,
      "manifest_sha256": "b6394bb3a7efb67badc416be873e4e48d34f4881a971b518484030157414bf87",
      "release": "v2_2"
    },
    {
      "files_checked": 52,
      "manifest_sha256": "8a8aac0391e6e7918f5cf65788eca605a5fcc963de35db85415bb627c2d570ed",
      "release": "v2_3"
    },
    {
      "files_checked": 59,
      "manifest_sha256": "6f370b06ba2755933a8f222b701d526d89743395e19b213edd44255849959466",
      "release": "v2_4"
    },
    {
      "files_checked": 42,
      "manifest_sha256": "50222654333314f44f1e0156e79abead20041713cde1645560bac24431a62d21",
      "release": "v2_5"
    }
  ],
  "schema": "passport-review-exhibit-v1",
  "scope": "Recorded synthetic decisions, not live browser verification or facts about offers"
};
