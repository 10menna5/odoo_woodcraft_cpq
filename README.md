# Woodcraft CPQ — Custom Furniture & Kitchen Quoting (Odoo 17)

A **Configure, Price, Quote (CPQ)** module built for **Odoo 17 Community** (`sale_management`, `sale_margin`) to standardize custom kitchen and wardrobe pricing, enforce profit margin thresholds, and provide monthly quotation analytics.

## Table of Contents

* [Overview & Problem Solved](#overview--problem-solved)
* [Module Architecture](#module-architecture)
* [Pricing Formulas](#pricing-formulas)
* [Approval Workflow & Notifications](#approval-workflow--notifications)
* [Access Control (Roles)](#access-control-roles)
* [Installation & Setup](#installation--setup)
* [Screenshots](#screenshots)
* [Test Cases Verification](#test-cases-verification)

## Overview & Problem Solved

Previously, custom furniture quotations were calculated manually across spreadsheets, leading to inconsistent formulas, outdated raw material prices, and occasional quotes issued below actual cost. **Woodcraft CPQ** solves this by:

* Centralizing material, finish, countertop, and accessory price lists.
* Dynamically reading business coefficients (`wall_factor`, `waste_percent`, `margin_percent`, `min_margin_percent`) from Odoo System Parameters (`ir.config_parameter`) without code changes.
* Blocking confirmation of low-margin quotations until reviewed and approved by a CPQ Manager.
* Providing a monthly Pivot & Graph report tracking quotation volume, confirmation rates, and average profit margins.

## Module Architecture

| Model / File | Purpose | 
| ----- | ----- | 
| `cpq.config` (`Cpq_config.py`) | Interactive configurator wizard for **Kitchen** and **Wardrobe** items; computes net cost and selling price and creates/updates the corresponding `sale.order.line`. | 
| `abstract.details` (`cpq_fields.py`) | Abstract base model enforcing positive pricing (`price > 0`) inherited by `materials`, `finish`, `countertop`, and `accessories`. | 
| `accessories.order` (`cpq_fields.py`) | One2many accessory lines linked to `cpq.config` calculating `quantity × unit_price`. | 
| `sale.order` (`model_sale_order.py`) | Extends quotations with margin calculation (`cpq_margin_percent`), approval state machine (`cpq_approval_state`), manager approval/rejection actions, chatter notifications, and reporting counters. | 
| `sale.order.line` (`model_sale_order_line.py`) | Links order lines back to `cpq.config` (`cpq_config_ids`) and provides `Add Kitchen` / `Add Wardrobe` wizard launchers. | 
| `cpq_analysis.xml` | Custom Pivot and Bar Graph views under **Sales → Reporting → Quotation Analysis**. | 

## Pricing Formulas

All calculations are executed dynamically inside `cpq.config._compute_subtotal_price`:

### 1. Kitchen

```text
equivalent_meters = base_meters + (wall_meters × wall_factor)
material_cost     = equivalent_meters × (material_price + finish_price)
countertop_cost   = countertop_price × countertop_length
accessories_cost  = Σ (accessory_price × quantity)

total_cost        = material_cost × (1 + waste%) + countertop_cost + accessories_cost
selling_price     = total_cost × (1 + margin%)
```

### 2. Wardrobe

```text
area              = width × height
material_cost     = area × (material_price + finish_price)
accessories_cost  = Σ (accessory_price × quantity)

total_cost        = material_cost × (1 + waste%) + accessories_cost
selling_price     = total_cost × (1 + margin%)
```

### 3. Order Margin (Markup on Cost)

```text
margin% = ((amount_untaxed - total_cost) / total_cost) × 100
```

*(When confirmed from the wizard via `action_confirm_cpq`, the line links to `woodcraft_cpq.product_custom_kitchen` or `woodcraft_cpq.product_custom_wardrobe` with `price_unit = subtotal_price` and `purchase_price = total_cost`).*

## Approval Workflow & Notifications

To prevent Odoo transaction rollbacks when raising validation errors on `action_confirm`, approval submission is separated into a dedicated button (`action_cpq_request_approval`):

| State (`cpq_approval_state`) | Behavior | 
| ----- | ----- | 
| `none` | Default state when `cpq_margin_percent >= min_margin_percent`. Resets automatically if lines are edited and margin recovers. | 
| `waiting` | Triggered when the engineer clicks **Request Approval** on a low-margin quotation; posts a warning in the chatter. | 
| `approved` | Manager clicks **Approve** (`action_cpq_approve`); notifies the engineer via chatter (`partner_ids` mention) and unlocks **Confirm**. | 
| `rejected` | Manager clicks **Reject** (`action_cpq_reject`); notifies the engineer via chatter to revise pricing before re-requesting approval. | 

## Access Control (Roles)

Defined under the **CPQ** category (`module_category_cpq`):

* **Engineer (`group_cpq_engineer`):** Inherits `sales_team.group_sale_salesman`. Can create quotations and configure kitchens/wardrobes, but cannot view `cpq_total_cost`, `cpq_margin_percent`, or edit price lists.
* **Manager (`group_cpq_manager`):** Inherits `group_cpq_engineer`. Can view costs and margins, edit price lists, approve/reject low-margin quotations, and access the **Quotation Analysis** Pivot report.
* **Accountant (`group_cpq_accountant`):** Inherits `account.group_account_readonly` for read-only review of invoices and financial data.

## Installation & Setup

1. Clone or copy `woodcraft_cpq` into your Odoo `custom-addons` folder.
2. Make sure `sale_management` and `sale_margin` are installed in your database.
3. Restart the Odoo server, activate **Developer Mode**, click **Update Apps List**, and install **Woodcraft CPQ**.
4. Configure the business coefficients under **Settings → Technical → Parameters → System Parameters**:

| Key | Default Value | Description | 
| ----- | ----- | ----- | 
| `cpq.wall_factor` | `0.7` | Multiplier applied to kitchen wall units | 
| `cpq.waste_percent` | `10` | Waste percentage added to material & finish cost | 
| `cpq.margin_percent` | `20` | Standard markup percentage on total cost | 
| `cpq.min_margin_percent` | `10` | Minimum allowed margin before manager approval is required | 

5. Assign user roles (**Engineer**, **Manager**, **Accountant**) in **Settings → Users & Companies → Users**.

## Screenshots

### 1. Kitchen Configurator Wizard
![Kitchen Configurator Wizard](docs/screenshots/cpq_wizard_Kitchen.png)

### 2. Wardrobe Configurator Wizard
![Wardrobe Configurator Wizard](docs/screenshots/cpq_wizard_Wardrobe.png)

### 3. Low-Margin Approval Request
![Low-Margin Approval Request](docs/screenshots/approval.png)

### 4. Manager Approval Workflow
![Manager Approval Workflow](docs/screenshots/approval_workflow.png)

### 5. Chatter Notification to Engineer
![Chatter Notification](docs/screenshots/Chatter_Notification.png)

### 6. Monthly Quotation Analysis (Pivot Report)
![Monthly Pivot Report](docs/screenshots/pivot_report.png)

## Test Cases Verification

All core acceptance criteria from `requirements.md` have been tested and verified:

* [x] **Kitchen (0% waste, 0% margin):** Base 4m, Wall 3m, MDF (2,000), Acrylic (800), Granite 5m (1,500/m), 4 drawers, 20 hinges, 24 handles → **`26,540.00`**.
* [x] **Kitchen (10% waste, 20% margin):** Same inputs with default parameters → **`33,897.60`**.
* [x] **Wardrobe (10% waste, 20% margin):** Width 2m, Height 2.4m, MDF, Acrylic, no accessories → **`17,740.80`**.
* [x] **Approval Guard:** Quotations below `cpq.min_margin_percent` (e.g., `5.26%`) cannot be confirmed until approved by a CPQ Manager.
* [x] **Field-Level Security:** Engineers cannot see cost/margin fields or modify price lists.