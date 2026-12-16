x = 10:10:200;
my = [0.24, 0.15, 0.13, 0.13, 0.13, 0.12, 0.12, 0.12, 0.12, 0.12, 0.12, 0.12, 0.11, 0.11, 0.11, 0.11, 0.11, 0.11, 0.11, 0.11];
krum = [0.39, 0.37, 0.36, 0.37, 0.37, 0.35, 0.34, 0.34, 0.34, 0.35, 0.35, 0.34, 0.33, 0.34, 0.33, 0.32, 0.31, 0.31, 0.31, 0.30];
user = [0.40, 0.39, 0.38, 0.39, 0.38, 0.36, 0.36, 0.36, 0.35, 0.36, 0.36, 0.36, 0.34, 0.35, 0.34, 0.34, 0.33, 0.33, 0.32, 0.32];
avg = [0.40, 0.39, 0.38, 0.38, 0.37, 0.36, 0.36, 0.35, 0.34, 0.35, 0.35, 0.34, 0.33, 0.33, 0.32, 0.32, 0.31, 0.31, 0.30, 0.30];
dp = [0.42, 0.50, 0.51, 0.59, 0.62, 0.74, 0.60, 0.63, 0.61, 0.67, 0.71, 0.80, 0.77, 0.90, 1.00, 1.02, 1.11, 1.10, 1.29, 1.24];

colors = [
0  114  189;
237  177   32;
119  172   48;
217   83   25;
77   77   77;];
colors = colors/255;
mc = colors(4, :); % myagg
kc = colors(3, :); % krum
uc = colors(2, :); % udp
ac = colors(1, :); % avg
dpc = colors(5, :); % dp-brem

% mc = [62, 107, 7] / 255;
% kc = [237, 177, 32] / 255;
% uc = [126, 47, 142] / 255;
% ac = [217, 83, 25] / 255;
% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot four lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'FedAegis');
hold on; % Keep the current plot to add more lines.

plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');
plot(x, dp, '-', 'Marker', 'd', 'Color', dpc, 'LineWidth', 1.5, 'DisplayName', 'DP-BREM');

legend('Location', 'northwest', 'FontWeight', 'bold');

set(gca, 'FontSize', 28, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Training Loss', 'FontWeight', 'bold');
xlim([10, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.0, 1.3]); % Set the Y-axis limits.
yticks(0.1:0.2:1.3); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/mnist_huber_base_train_loss.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
