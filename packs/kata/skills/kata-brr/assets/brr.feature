---
id: BRR-ORD-001
domain: ordering
status: proposed
owners:
  - Product
---
@brr:BRR-ORD-001 @domain:ordering
Feature: Order cancellation

  Rule: A customer may cancel an order only before fulfilment begins

    Scenario: Cancel before fulfilment
      Given a confirmed order has not entered fulfilment
      When its authorised customer requests cancellation
      Then the order becomes cancelled
      And reserved inventory is released

    Scenario: Reject cancellation after fulfilment
      Given an order has entered fulfilment
      When its authorised customer requests cancellation
      Then cancellation is rejected
      And the order state remains unchanged
