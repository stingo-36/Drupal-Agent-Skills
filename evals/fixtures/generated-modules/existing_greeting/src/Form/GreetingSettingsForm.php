<?php

namespace Drupal\existing_greeting\Form;

use Drupal\Core\Form\ConfigFormBase;
use Drupal\Core\Form\FormStateInterface;

/**
 * Edits the public greeting.
 */
final class GreetingSettingsForm extends ConfigFormBase {

  /**
   * {@inheritdoc}
   */
  public function getFormId(): string {
    return 'existing_greeting_settings';
  }

  /**
   * {@inheritdoc}
   */
  protected function getEditableConfigNames(): array {
    return ['existing_greeting.settings'];
  }

  /**
   * {@inheritdoc}
   */
  public function buildForm(array $form, FormStateInterface $form_state): array {
    $form['greeting'] = [
      '#type' => 'textfield',
      '#title' => $this->t('Greeting'),
      '#required' => TRUE,
      '#maxlength' => 120,
      '#config_target' => 'existing_greeting.settings:greeting',
      '#default_value' => $this->config('existing_greeting.settings')->get('greeting') ?? 'Hello',
    ];
    return parent::buildForm($form, $form_state);
  }

}
