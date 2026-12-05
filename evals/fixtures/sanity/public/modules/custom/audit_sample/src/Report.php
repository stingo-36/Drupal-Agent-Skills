<?php

namespace Drupal\audit_sample;

/**
 * A small report service.
 */
final class Report {

  public function __construct(private readonly object $store) {}

  private function unusedLabel(): string {
    return 'Unused';
  }

}
