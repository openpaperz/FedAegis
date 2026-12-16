% =====
%% plot latency of global consensus
%% one epoch 4096txs, total 100,000txs
%% 4: 371tps confirm latency: 112.6s epoch: 11s
%% 15: 167tps confirm latency: 238s epoch: 24.5s
%% 30: 372tps confirm latency: 112.6s epoch: 11s
%% 45: 367tps confirm latency: 113.7s epoch: 11.2s
%% ...
%% 150:

% colors = [222 82 83;174 199 232;255 187 120; 152 223 138]; % Red, green, and blue, respectively.
colors = [
0  114  189;
% 237  177   32;
% 119  172   48;
217   83   25;];
colors = colors/255;

% consensus latency for 100 trainers. It doesn't change from 15 to 150 validators.
consensus_latency_spdl = 685; % ms
consensus_latency_my = 53; % ms

% message complexity for 150 validators processing 10 local models.
message_complexity_spdl = 5.48; % log(304500)
message_complexity_my = 4.45; % log(28050)

x = 1:2; % Number of X-axis tick labels.
y1 = [consensus_latency_spdl,consensus_latency_my; 0, 0];
y2 = [0, 0; message_complexity_spdl,message_complexity_my];

% data = [consensus_latency_spdl,consensus_latency_my; message_complexity_spdl,message_complexity_my];



% Set the figure window and aspect ratio.
desiredAspectRatio = 7.3/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.
% figWidth = 900;
% figHeight = figWidth / desiredAspectRatio; % Calculate the height to match the aspect ratio.
% figure('Position', [100, 100, figWidth, figHeight]);

% Create legend labels.
legendLabels = {'SPDL', 'FedAegis'};

% Create the bar chart.
% h = bar(data);

% for i = 1:numel(h)
%     h(i).FaceColor = colors(i, :);
% end

% Activate the left Y-axis.
yyaxis left;
% Draw the bars for the left Y-axis.
h1 = bar(x - 0.5, y1(:,1), 0.3); % First group of bars on the left Y-axis.
set(h1, 'FaceColor', colors(1, :));
hold on;
h2 = bar(x, y1(:, 2), 0.3); % Second group of bars on the left Y-axis.
set(h2, 'FaceColor', colors(2, :));
% Set the left Y-axis label.
ylabel('Consensus latency (ms)');
ylim([0 900]);
yticks(0:200:1000);
% Set the figure title.
% title('Bar Chart with Left and Right Y-Axes');

% xlabel('Number of Validators per Shard (\times 15)');
% ylabel('Time of Global Consensus for One Model (\times 10s)');

% Activate the right Y-axis.
yyaxis right;
% Draw the bars for the right Y-axis.
h3 = bar(x, y2(:,1), 0.3); % First group of bars on the right Y-axis, using the same color as the first group on the left.
set(h3, 'FaceColor', colors(1, :));
h4 = bar(x + 0.5, y2(:,2), 0.3); % Second group of bars on the right Y-axis, using the same color as the second group on the left.
set(h4, 'FaceColor', colors(2, :));
% Set the right Y-axis label.
ylabel('Message complexity (log10)');

% xtick_positions = [x - 0.1, x + 0.1];
% xticklabels();
% Remove the default X-axis tick labels.
xticks([]);

% Customize the X-axis tick labels by adding line breaks manually.
% xtick_positions = [x - 0.1, x + 0.1];
xtick_labels = {'Consensus latency', 'Message complexity'};
for i = 1:length(xtick_labels)
  label = xtick_labels{i};
  y_offset = -0.05 * (length(xtick_labels{1}) - 1) + 0.7; % Adjust the vertical offset.
  text(0.5*i + (i-1)*1.5, y_offset, label, 'HorizontalAlignment', 'center', 'VerticalAlignment', 'top', 'FontSize', 26, 'FontName', 'Times New Roman');
end
% Set the X-axis ticks and labels.
set(gca, 'FontSize', 26, 'FontName', 'Times New Roman', 'FontWeight', 'bold');

% Configure the legend.
legend(legendLabels, 'FontWeight','bold', 'Location', 'northeast');

% Set the labels and ticks of both Y-axes to black.
ax = gca;
set(ax.YAxis(1), 'Color', 'k', 'TickLabelColor', 'k');
set(ax.YAxis(2), 'Color', 'k', 'TickLabelColor', 'k');
% yyaxis left;
% set(gca, 'YColor', 'k', 'YTickLabelColor', 'k');
% yyaxis right;
% set(gca, 'YColor', 'k', 'YTickLabelColor', 'k');

% Set the Y-axis tick range and spacing.
% ylim([0 1.11]); % Adjust the limits as needed.
% yticks(0:0.2:1); % Adjust the tick spacing as needed.

%Location=[0.74,0.78,0.1,0.1]);%Location=[0.75,0.75,0.1,0.1]


% Display the figure.
grid off;
exportgraphics(gca, './image/consensus_latency.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
