# Furniture CPQ

Client requirements for a custom quotation module on Odoo Sales.

| | |
|---|---|
| Client | Furniture and kitchen factory |
| Platform | Odoo 17 Community |
| Base apps | Sales, Sale Margin |
| Version | 1.1 |
| Status | Draft |

## Background

The factory builds custom kitchens, wardrobes, and bedroom sets to the customer's measurements. After a site visit, an engineer prepares a quotation for the customer.

## Problem

- Pricing is calculated in Excel and partly by hand, and every engineer uses a different method.
- Material prices (wood, marble, accessories) change often, and the spreadsheet is not always updated.
- Some quotations have been issued below actual cost.
- A small change requested by the customer forces the engineer to recalculate everything.

## Goals

- One consistent pricing method for all engineers.
- Prices and coefficients maintained by the owner without a developer.
- Faster, error-free quotations that protect the profit margin.

## Phases

| Phase | Scope |
|---|---|
| 1 | Kitchen and wardrobe pricing, price lists, approval on low margin, access rights. |
| 2 | Tiered discounts, installation cost, door pricing, monthly report, price snapshot on confirmation. |

Items marked as Phase 2 below are agreed but not part of the first delivery.

## Quotation Flow

1. The engineer creates a quotation and selects the customer.
2. The engineer adds a **kitchen** or a **wardrobe** item.
3. The engineer enters the specifications (see the tables below).
4. The system calculates the price and adds it as a sale order line with a detailed description.
5. The engineer can add manual lines next to it (delivery, installation, special requests).
6. If the margin is below the minimum, the engineer requests manager approval before confirming.

### Kitchen Inputs

| Input | Type |
|---|---|
| Base units length (m) | Number |
| Wall units length (m) | Number |
| Material | Choice from list |
| Finish | Choice from list |
| Countertop type | Choice from list, optional |
| Countertop length (m) | Number |
| Accessories | Lines of accessory and quantity |
| Notes | Free text |

### Wardrobe Inputs

| Input | Type |
|---|---|
| Width, height, depth (m) | Numbers |
| Doors count | Whole number |
| Door type | Hinged or Sliding |
| Material | Choice from list |
| Finish | Choice from list |
| Accessories | Lines of accessory and quantity |
| Notes | Free text |

The engineer never enters prices, waste, or margin. These come from the settings.

## Pricing Rules

| Rule | Description |
|---|---|
| Material | Each material has a price. Kitchens use it per linear meter, wardrobes per square meter. |
| Finish | Each finish has a price, applied the same way as the material. |
| Wall units | Priced at a fixed share of base units, set by the wall factor (default 0.7). |
| Countertop | Priced per linear meter by type (marble, granite). |
| Accessories | Fixed price per piece. |
| Waste | Configurable percentage added to the material and finish cost only. |
| Margin | Configurable percentage added on top of the total cost (markup on cost). |
| Minimum margin | Configurable. A quotation below it needs manager approval. |
| Discount | Tiered discount when the total passes defined thresholds (Phase 2). |
| Installation | Fixed amount or percentage, optional per quotation (Phase 2). |
| Doors | Priced per door (Phase 2). |

### Formulas

**Kitchen**

```
equivalent_meters = base_meters + wall_meters x wall_factor
material_cost     = equivalent_meters x (material_price + finish_price)
countertop_cost   = countertop_price x countertop_length
accessories_cost  = sum(accessory_price x quantity)

cost  = material_cost x (1 + waste%) + countertop_cost + accessories_cost
price = cost x (1 + margin%)
```

**Wardrobe**

```
area             = width x height
material_cost    = area x (material_price + finish_price)
accessories_cost = sum(accessory_price x quantity)

cost  = material_cost x (1 + waste%) + accessories_cost
price = cost x (1 + margin%)
```

### Margin Definition

Margin is calculated as a markup on cost:

```
margin% = (selling_price - cost) / cost x 100
```

Example: cost 1000 and price 1200 gives a margin of 20%.

## Worked Examples

All examples use this price list and these settings.

| Item | Price |
|---|---|
| Material: MDF | 2,000 |
| Finish: Acrylic | 800 |
| Countertop: Granite | 1,500 per meter |
| Accessory: Drawer | 300 |
| Accessory: Hinge | 20 |
| Accessory: Handle | 15 |

| Setting | Value |
|---|---|
| Wall factor | 0.7 |
| Waste | 10% |
| Margin | 20% |
| Minimum margin | 10% |

### Example 1: Kitchen, no waste and no margin

Input: base 4 m, wall 3 m, MDF, Acrylic, granite 5 m, accessories 4 drawers, 20 hinges, 24 handles. Waste and margin are set to 0.

| Step | Calculation | Result |
|---|---|---|
| Equivalent meters | 4 + 3 x 0.7 | 6.1 |
| Material and finish | 6.1 x (2,000 + 800) | 17,080 |
| Countertop | 1,500 x 5 | 7,500 |
| Accessories | 4x300 + 20x20 + 24x15 | 1,960 |
| **Total** | 17,080 + 7,500 + 1,960 | **26,540** |

### Example 2: Same kitchen with the default settings

| Step | Calculation | Result |
|---|---|---|
| Material and finish with waste | 17,080 x 1.10 | 18,788 |
| Cost | 18,788 + 7,500 + 1,960 | 28,248 |
| **Selling price** | 28,248 x 1.20 | **33,897.60** |

### Example 3: Wardrobe

Input: width 2 m, height 2.4 m, MDF, Acrylic, no accessories.

| Step | Calculation | Result |
|---|---|---|
| Area | 2 x 2.4 | 4.8 |
| Material and finish | 4.8 x 2,800 | 13,440 |
| Cost with waste | 13,440 x 1.10 | 14,784 |
| **Selling price** | 14,784 x 1.20 | **17,740.80** |

### Example 4: Approval check

Minimum margin is 10%.

| Cost | Selling price | Margin | Result |
|---|---|---|---|
| 950 | 1,000 | 5.26% | Approval required |
| 1,000 | 1,100 | 10.00% | No approval (not below minimum) |
| 950 | 1,200 | 26.32% | No approval |

## Price Management

- The owner edits all prices and coefficients from a settings screen.
- Changing a price affects new quotations only. Existing quotations keep their original prices (full price snapshot on confirmation in Phase 2).

## Access Rights

| Role | Permissions |
|---|---|
| Engineer | Create quotations. Cannot see or edit prices, cost, or margin settings. |
| Manager | Edit prices and coefficients. Approve or reject low-margin quotations. Sees cost. |
| Accountant | View invoices and reports only. |

The Manager role includes everything the Engineer can do.

## Approval Flow

A quotation whose margin is below the minimum margin needs manager approval before it can be confirmed.

| State | Meaning |
|---|---|
| None | No approval needed. |
| Waiting | The engineer requested approval. |
| Approved | The manager approved. The engineer can confirm. |
| Rejected | The manager rejected. The engineer must revise the pricing. |

Rules:

1. Confirming a low-margin quotation without approval is blocked with a clear message.
2. The engineer requests approval with a dedicated button, which posts a message in the chatter.
3. Only a manager can approve or reject, and only while the state is Waiting.
4. If the engineer edits the lines and the margin rises above the minimum, the state returns to None automatically.
5. A rejected quotation can request approval again after the pricing is revised.

## Reports

- A clean quotation PDF showing the details of each item and a clear total (Phase 2 for the custom layout).
- A monthly report showing the number of quotations, the confirmed ones, and the average margin (Phase 2).

## Notifications

When a manager approves or rejects a quotation, the engineer is notified through the chatter.

## Validation

- Dimensions and quantities must be greater than zero.
- Every price in the price lists must be greater than zero.
- A quotation cannot be confirmed without a material and a finish selected.

## Out of Scope

- Manufacturing and production orders.
- Customer portal.
- Shipping integration.

## Test Cases

The module is accepted when its results match the hand calculations in Worked Examples:

1. Kitchen with waste and margin at 0 gives 26,540.
2. Same kitchen with the default settings gives 33,897.60.
3. Wardrobe with the default settings gives 17,740.80.
4. A quotation with a 5.26% margin cannot be confirmed without approval.
5. An engineer cannot see the cost or edit any price.

## Change Log

| Version | Date | Notes |
|---|---|---|
| 1.0 | | Initial draft |
| 1.1 | 2026-11-29 | Added wardrobe inputs, formulas, worked examples, approval flow, phases, and settings. |
