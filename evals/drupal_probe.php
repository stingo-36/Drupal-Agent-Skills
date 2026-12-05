<?php

/**
 * Runs checks against a fresh, disposable Drupal installation.
 */

use Drupal\Core\DrupalKernel;
use Drupal\Core\Site\Settings;
use Drupal\user\Entity\Role;
use Drupal\user\Entity\User;
use GuzzleHttp\Client;
use GuzzleHttp\Cookie\CookieJar;
use Psr\Http\Message\ResponseInterface;
use Symfony\Component\HttpFoundation\Request;

function result(string $check, mixed $actual, mixed $expected): void {
  print json_encode([
    'check' => $check,
    'status' => $actual === $expected ? 'passed' : 'failed',
    'actual' => $actual,
    'expected' => $expected,
  ], JSON_THROW_ON_ERROR) . PHP_EOL;
}

function login(Client $client, string $name, string $password): void {
  $fields = hiddenFields($client->get('/user/login'), 'user-login-form');
  if (($fields['form_id'] ?? NULL) !== 'user_login_form') {
    throw new RuntimeException('The Drupal login form was unavailable.');
  }
  $response = $client->post('/user/login', ['form_params' => $fields + [
    'name' => $name, 'pass' => $password, 'op' => 'Log in',
  ], 'allow_redirects' => FALSE]);
  result("Login form accepts $name", in_array($response->getStatusCode(), [302, 303], TRUE), TRUE);
}

function hiddenFields(ResponseInterface $page, string $form_id): array {
  $document = new DOMDocument();
  $previous = libxml_use_internal_errors(TRUE);
  try {
    $document->loadHTML((string) $page->getBody());
  }
  finally {
    libxml_clear_errors();
    libxml_use_internal_errors($previous);
  }
  $fields = [];
  $xpath = new DOMXPath($document);
  foreach ($xpath->query('//form[@id="' . $form_id . '"]//input[@type="hidden"]') as $input) {
    $fields[$input->getAttribute('name')] = $input->getAttribute('value');
  }
  return $fields;
}

// Require a marker written by the temporary-site driver before bootstrapping.
$fixture_marker = dirname((string) getcwd()) . '/.disposable-release-fixture';
if (!is_file($fixture_marker) || !is_file('sites/default/settings.php')) {
  throw new RuntimeException('Expected a freshly installed disposable release fixture.');
}
$loader = require 'autoload.php';
$request = Request::create('http://127.0.0.1:8491/');
$kernel = DrupalKernel::createFromRequest($request, $loader, 'prod');
$kernel->boot();
$kernel->preHandle($request);
$container = $kernel->getContainer();
$password = trim(file_get_contents($fixture_marker));

switch ($argv[1] ?? '') {
  case 'prepare':
    if (!Settings::get('hash_salt') || $container->get('database')->driver() !== 'sqlite') {
      throw new RuntimeException('Refusing to provision this non-fixture database.');
    }
    $container->get('module_installer')->install([
      'dynamic_page_cache', 'file', 'plain_notice', 'existing_greeting', 'clean_sample',
    ]);
    $container = $kernel->getContainer();
    foreach (['anonymous', 'authenticated'] as $role_id) {
      Role::load($role_id)->revokePermission('access content')->save();
    }
    foreach ([
      'fixture_reader' => ['access content'],
      'fixture_editor' => ['access content', 'edit existing greeting'],
    ] as $role_id => $permissions) {
      Role::create(['id' => $role_id, 'label' => $role_id, 'permissions' => $permissions])->save();
      User::create(['name' => $role_id, 'mail' => "$role_id@example.invalid", 'pass' => $password,
        'status' => 1, 'roles' => [$role_id]])->save();
    }
    result('Supported fixture extensions enabled', array_values(array_intersect(
      ['plain_notice', 'existing_greeting', 'clean_sample'],
      array_keys($container->get('module_handler')->getModuleList())
    )), ['plain_notice', 'existing_greeting', 'clean_sample']);
    result('Core runtime matches the release', \Drupal::VERSION, $argv[2]);
    result('SQLite runtime observed', $container->get('database')->driver(), 'sqlite');
    $typed = $container->get('config.typed')->get('existing_greeting.settings');
    result('Greeting default installed with typed schema', [$typed->get('greeting')->getValue(),
      $typed->get('greeting')->getDataDefinition()->getDataType()], ['Hello', 'label']);
    $block = $container->get('plugin.manager.block')->createInstance('clean_sample_card');
    result('Attribute-discovered clean block matches its theme hook', $block->build()['#theme'], 'clean_sample_card');
    $build = $block->build();
    $build['#title'] = '<strong>Fixture title</strong>';
    $markup = (string) $container->get('renderer')->renderInIsolation($build);
    result('Discovered Twig template escapes supplied title', str_contains($markup, '&lt;strong&gt;Fixture title&lt;/strong&gt;'), TRUE);
    $container->get('module_handler')->loadAll();
    result('Legacy validator availability matches core major', function_exists('file_validate_extensions'), str_starts_with(\Drupal::VERSION, '10.'));
    $constraint = $container->get('validation.constraint')->create('FileExtension', ['extensions' => 'txt']);
    result('FileExtension replacement constraint resolves', $constraint->extensions, 'txt');
    if (($argv[3] ?? '') === 'legacy') {
      $config = $container->get('config.factory')->getEditable('existing_greeting.settings');
      $config->clear('langcode')->save();
      result('Legacy configuration fixture has no language code', $config->get('langcode'), NULL);
    }
    break;

  case 'web':
    $options = ['base_uri' => 'http://127.0.0.1:8491', 'http_errors' => FALSE, 'timeout' => 15];
    $guest = new Client($options);
    $reader = new Client($options + ['cookies' => new CookieJar()]);
    $editor = new Client($options + ['cookies' => new CookieJar()]);
    result('Anonymous cannot read protected notice', $guest->get('/plain-notice')->getStatusCode(), 403);
    login($reader, 'fixture_reader', $password);
    login($editor, 'fixture_editor', $password);
    $notice = $reader->get('/plain-notice');
    result('Notice controller renders translated plain-text response', [$notice->getStatusCode(),
      str_starts_with($notice->getHeaderLine('Content-Type'), 'text/plain'), (string) $notice->getBody()], [200, TRUE, 'Welcome']);
    $before = $reader->get('/hello');
    result('Existing greeting route preserves its default', [$before->getStatusCode(), str_contains((string) $before->getBody(), 'Hello')], [200, TRUE]);
    result('Greeting page warms the real Drupal dynamic cache', $reader->get('/hello')->getHeaderLine('X-Drupal-Dynamic-Cache'), 'HIT');
    $settings_path = '/admin/config/system/greeting';
    result('Reader lacks the settings permission', $reader->get($settings_path)->getStatusCode(), 403);
    $settings = $editor->get($settings_path);
    result('Editor can load settings form', $settings->getStatusCode(), 200);
    $fields = hiddenFields($settings, 'existing-greeting-settings');
    result('Drupal settings form has a session token', isset($fields['form_token']), TRUE);
    $value = 'Fixture revised & verified';
    $body = $fields + ['greeting' => $value, 'op' => 'Save configuration'];
    $response = $editor->post($settings_path, ['form_params' => $body]);
    $body = (string) $response->getBody();
    $saved = str_contains($body, 'The configuration options have been saved.');
    if (!$saved) {
      $visible = preg_replace('/\s+/', ' ', trim(strip_tags($body)));
      $message = strstr($visible, ' Greeting settings Greeting ', TRUE) ?: $visible;
      result('Settings form failure diagnosis', [$response->getStatusCode(), array_keys($fields), substr($message, -350)], []);
    }
    result('Settings form reports a successful save', $saved, TRUE);
    $after = (string) $reader->get('/hello')->getBody();
    result('Greeting save invalidates cached output and escapes text', str_contains($after, 'Fixture revised &amp; verified'), TRUE);
    $new_fields = hiddenFields($editor->get($settings_path), 'existing-greeting-settings');
    $new_fields['form_token'] = 'invalid-fixture-token';
    $editor->post($settings_path, ['form_params' => $new_fields + ['greeting' => 'Rejected value', 'op' => 'Save configuration']]);
    $after = (string) $reader->get('/hello')->getBody();
    result('Invalid token cannot overwrite the saved setting', str_contains($after, 'Fixture revised &amp; verified') && !str_contains($after, 'Rejected value'), TRUE);
    break;

  default:
    throw new InvalidArgumentException('Expected prepare or web.');
}
