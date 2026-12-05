<?php

namespace Drupal\existing_greeting\Controller;

/**
 * Renders the greeting page.
 */
final class GreetingController {

  /**
   * Returns the greeting render array.
   */
  public function page(): array {
    return ['#markup' => 'Hello'];
  }

}
