<?php

namespace Drupal\Tests\existing_greeting\Functional;

use Drupal\Tests\BrowserTestBase;

/**
 * Covers settings and rendering for the greeting module.
 *
 * @group existing_greeting
 */
final class GreetingTest extends BrowserTestBase {

  protected static $modules = ['existing_greeting'];
  protected $defaultTheme = 'stark';

  public function testGreetingPermissionsAndRendering(): void {
    $this->drupalLogin($this->drupalCreateUser(['access content']));
    $this->drupalGet('hello');
    $this->assertSession()->statusCodeEquals(200);
    $this->assertSession()->pageTextContains('Hello');
    $this->drupalGet('admin/config/system/greeting');
    $this->assertSession()->statusCodeEquals(403);

    $this->drupalLogin($this->drupalCreateUser(['access content', 'edit existing greeting']));
    $this->drupalGet('admin/config/system/greeting');
    $this->submitForm(['greeting' => '<em>Bienvenue</em>'], 'Save configuration');
    $this->drupalGet('hello');
    $this->assertSession()->pageTextContains('<em>Bienvenue</em>');
  }

}
