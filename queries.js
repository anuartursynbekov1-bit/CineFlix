printjson(db.users.findOne(
  { _id: "u104", "plan.until": { $gt: ISODate("2026-12-20T18:00:00Z") } },
  { _id: 0, "plan.tier": 1 }
));

printjson(db.titles.findOne(
  { _id: "t208" },
  { _id: 0, name: 1, durationSec: 1, stats: 1 }
));

printjson(db.watch_history.updateOne(
  { _id: "s901", userId: "u104",
    updatedAt: { $lt: ISODate("2026-12-20T18:17:00Z") } },
  { $set: { positionSec: NumberInt(1020),
            updatedAt: ISODate("2026-12-20T18:17:00Z") } },
  { writeConcern: { w: "majority" } }
));
