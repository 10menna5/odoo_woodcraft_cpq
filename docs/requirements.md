# Furniture CPQ

Client requirements for a custom quotation module on Odoo Sales.

| | |
|---|---|
| Client | Furniture and kitchen factory |
| Platform | Odoo 17 Community |
| Base apps | Sales, Contacts |
| Status | Draft v1 |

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

## Quotation Flow

1. The engineer creates a quotation and selects the customer.
2. The engineer adds a **kitchen line** or a **wardrobe line**.
3. The engineer enters the specifications:
   - Linear meters of base units and wall units.
   - Material type.
   - Finish type.
   - Countertop type and length.
   - Accessories with quantities (drawers, hinges, handles, shelves).
4. The system calculates the price and adds it as a sale order line with a detailed description.
5. The engineer can add manual lines next to it (delivery, installation, special requests).

## Pricing Rules

| Rule | Description |
|---|---|
| Unit price | Price per linear meter, different for base and wall units. |
| Material | Each material has its own price or coefficient (MDF, HDF, beech wood). |
| Finish | Each finish adds a cost (laminate, acrylic, PVC). |
| Countertop | Priced per linear meter by type (marble, granite). |
| Accessories | Fixed price per piece. |
| Waste | Configurable waste percentage added to material cost. |
| Margin | Default profit margin added on top of cost. |
| Discount | Tiered discount when the total passes defined thresholds. |
| Installation | Fixed amount or percentage, optional per quotation. |

## Price Management

- The owner edits all prices and coefficients from a settings screen.
- Changing a price affects new quotations only. Existing quotations keep their original prices.

## Access Rights

| Role | Permissions |
|---|---|
| Engineer | Create quotations. Cannot edit prices or margin. |
| Manager | Edit prices and coefficients. Approve discounts above 10%. |
| Accountant | View invoices and reports only. |

## Approvals

A quotation whose margin falls below the minimum margin requires manager approval before it can be confirmed.

## Reports

- A clean quotation PDF showing the details of each item and a clear total.
- A monthly report showing the number of quotations, the confirmed ones, and the average margin.

## Notifications

When a manager approves or rejects a quotation, the engineer is notified through the chatter.

## Validation

- Dimensions and quantities must be greater than zero.
- A quotation cannot be confirmed without a material and a finish selected.

## Out of Scope

- Manufacturing and production orders.
- Customer portal.
- Shipping integration.

## Test Cases

The client will verify the system with sample quotations calculated by hand first. The module is accepted when its results match the manual calculation.

Sample cases with exact numbers will be added here before development starts.

## Change Log

| Version | Date | Notes |
|---|---|---|
| 1.0 | | Initial draft |
