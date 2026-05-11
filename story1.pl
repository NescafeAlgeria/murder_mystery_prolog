% =========================================
% Suspects
% =========================================

suspect(clyde).
suspect(roxanne).

% =========================================
% Victim
% =========================================

victim(jim).

% =========================================
% Crime Scene
% =========================================

crime_scene(wrestling_ring).

% =========================================
% Opportunity / Presence
% =========================================

location(roxanne, wrestling_ring).

% Clyde was not explicitly placed at the crime scene
% so we omit:
% location(clyde, wrestling_ring).

% =========================================
% Motives
% =========================================

motive(clyde, revenge).

motive(roxanne, revenge).

% =========================================
% Cause of Death
% =========================================

cause_of_death(jim, bleach).

% =========================================
% Weapon Access
% =========================================

has_access(clyde, bleach).
has_access(roxanne, bleach).

% =========================================
% Suspicious Behavior
% =========================================

lied(roxanne).

% Roxanne initially avoided mentioning
% the pharmacy purchase until prompted.

% =========================================
% Ground Truth
% =========================================

gold_truth(roxanne).